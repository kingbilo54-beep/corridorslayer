"""World-space collision geometry derived from the rendered idle silhouettes.

Each strip is a rectangle in sprite-centered coordinates. Keeping the separate
strips preserves large gaps between limbs. No image processing runs in combat.
"""
import json
import math
from functools import lru_cache
from pathlib import Path

from combat_tactics import segment_circle_time

with Path(__file__).with_name('collision_shapes.json').open(encoding='utf-8') as source:
    SHAPES = {key: tuple(map(tuple, value)) for key, value in json.load(source).items()}


@lru_cache(maxsize=256)
def strips(kind, facing_right=False):
    shape = SHAPES.get(kind) or ((-30., -12., 30., 12.),
                                (-26., -22., 26., 22.),
                                (-16., -28., 16., 28.))
    return tuple((-r, t, -l, b) for l, t, r, b in shape) if facing_right else shape


@lru_cache(maxsize=256)
def _bounds(shape):
    return (min(r[0] for r in shape), min(r[1] for r in shape),
            max(r[2] for r in shape), max(r[3] for r in shape))


def _overlaps(a, b):
    return a[0] <= b[2] and a[2] >= b[0] and a[1] <= b[3] and a[3] >= b[1]


def extent(kinds):
    return max((max(abs(v) for v in rect) for key in kinds
                for rect in SHAPES.get(key, ())), default=30.)


def _rect_time(a, b, rect):
    lo, hi = 0., 1.
    for start, end, lower, upper in ((a[0], b[0], rect[0], rect[2]),
                                    (a[1], b[1], rect[1], rect[3])):
        delta = end - start
        if abs(delta) < 1e-12:
            if not lower <= start <= upper:
                return None
        else:
            x, y = sorted(((lower-start)/delta, (upper-start)/delta))
            lo, hi = max(lo, x), min(hi, y)
            if lo > hi:
                return None
    return lo


def sweep_shape(start, end, shape, radius=0.):
    """Earliest circle-versus-strip contact, including rounded corners."""
    box = (min(start[0], end[0])-radius, min(start[1], end[1])-radius,
           max(start[0], end[0])+radius, max(start[1], end[1])+radius)
    if not shape or not _overlaps(box, _bounds(shape)):
        return None
    best = None
    for l, t, r, b in shape:
        if not _overlaps(box, (l,t,r,b)):
            continue
        if radius <= 0:
            times = [_rect_time(start, end, (l, t, r, b))]
        else:
            times = [_rect_time(start, end, (l-radius, t, r+radius, b)),
                     _rect_time(start, end, (l, t-radius, r, b+radius))]
            times.extend(segment_circle_time(*start, *end, x, y, radius)
                         for x, y in ((l, t), (r, t), (l, b), (r, b)))
        for time in times:
            if time is not None and (best is None or time < best):
                best = time
    return best


def local(point, center, angle=0.):
    x, y = point[0]-center[0], point[1]-center[1]
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return c*x-s*y, s*x+c*y


def moving_shape_time(start, end, center_start, center_end, shape, radius=0., angle=0.):
    return sweep_shape(local(start, center_start, angle), local(end, center_end, angle),
                       shape, radius)


def moving_capsule_time(start, end, center_start, center_end, shape, direction,
                        rear, front, radius, angle=0.):
    """Sweep a projectile's visible core against moving sprite strips."""
    a, b = local(start, center_start, angle), local(end, center_end, angle)
    ux, uy = local(direction, (0., 0.), angle)
    norm = math.hypot(ux, uy) or 1.
    ux, uy = ux/norm, uy/norm
    xs = (a[0]+ux*rear, a[0]+ux*front, b[0]+ux*rear, b[0]+ux*front)
    ys = (a[1]+uy*rear, a[1]+uy*front, b[1]+uy*rear, b[1]+uy*front)
    box = (min(xs)-radius, min(ys)-radius, max(xs)+radius, max(ys)+radius)
    if not shape or not _overlaps(box, _bounds(shape)):
        return None
    if rear == front:
        return sweep_shape(a, b, shape, radius)
    ends = [((a[0]+ux*d, a[1]+uy*d), (b[0]+ux*d, b[1]+uy*d))
            for d in (rear, front)]
    best = None
    for rect in shape:
        if not _overlaps(box, rect):
            continue
        initial = sweep_shape(ends[0][0], ends[1][0], (rect,), radius)
        if initial is not None:
            return 0.
        times = [sweep_shape(x, y, (rect,), radius) for x, y in ends]
        # A rectangle corner can also cross the side of the moving capsule.
        length = front - rear
        x0, y0 = ends[0][0]
        x1, y1 = ends[0][1]
        for x, y in ((rect[0],rect[1]), (rect[2],rect[1]),
                     (rect[0],rect[3]), (rect[2],rect[3])):
            def projected(px, py):
                dx, dy = x-px, y-py
                return dx*ux+dy*uy, -dx*uy+dy*ux
            p, q = projected(x0,y0), projected(x1,y1)
            times.append(_rect_time(p, q, (0., -radius, length, radius)))
        for t in times:
            if t is not None and (best is None or t < best):
                best = t
    return best


def segment_hits_shape(start, end, center, shape, radius=0., angle=0.):
    return moving_shape_time(start, end, center, center, shape, radius, angle) is not None


def polygon_hits_shape(points, center, shape, angle=0.):
    """Convex effect polygon against the rotated ship's local strips."""
    poly = [local(p, center, angle) for p in points]
    axes = [(1., 0.), (0., 1.)]
    for a, b in zip(poly, poly[1:] + poly[:1]):
        axes.append((a[1]-b[1], b[0]-a[0]))
    for l, t, r, b in shape:
        corners = ((l,t), (r,t), (r,b), (l,b))
        for x, y in axes:
            p = [a*x+c*y for a,c in poly]
            q = [a*x+c*y for a,c in corners]
            if max(p) < min(q) or max(q) < min(p):
                break
        else:
            return True
    return False


def bodies_touch(start, end, other_start, other_end, shape, other_shape,
                 angle=0.):
    """Swept axis-aligned sprite strips against a rotated ship rectangle.

    Separating axes are the normals of both rectangles. Motion is relative.
    """
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    axes = ((1., 0.), (0., 1.), (c, -s), (s, c))
    dx, dy = start[0]-other_start[0], start[1]-other_start[1]
    vx = end[0]-other_end[0]-dx
    vy = end[1]-other_end[1]-dy
    if not shape or not other_shape:
        return False
    a = _bounds(shape)
    b = _bounds(other_shape)
    bx, by = (b[0]+b[2])/2, (b[1]+b[3])/2
    bw, bh = (b[2]-b[0])/2, (b[3]-b[1])/2
    rx, ry = c*bx+s*by, -s*bx+c*by
    ex, ey = abs(c)*bw+abs(s)*bh, abs(s)*bw+abs(c)*bh
    swept = (min(dx,dx+vx)+a[0], min(dy,dy+vy)+a[1],
             max(dx,dx+vx)+a[2], max(dy,dy+vy)+a[3])
    if not _overlaps(swept, (rx-ex, ry-ey, rx+ex, ry+ey)):
        return False
    for a in shape:
        ax, ay = (a[0]+a[2])/2, (a[1]+a[3])/2
        aw, ah = (a[2]-a[0])/2, (a[3]-a[1])/2
        for b in other_shape:
            bx, by = (b[0]+b[2])/2, (b[1]+b[3])/2
            bw, bh = (b[2]-b[0])/2, (b[3]-b[1])/2
            # pygame rotates counterclockwise in screen coordinates.
            rx, ry = c*bx+s*by, -s*bx+c*by
            lo, hi = 0., 1.
            for ux, uy in axes:
                offset = (dx+ax-rx)*ux + (dy+ay-ry)*uy
                speed = vx*ux+vy*uy
                radius = (aw*abs(ux)+ah*abs(uy)
                          + bw*abs(c*ux-s*uy)+bh*abs(s*ux+c*uy))
                if abs(speed) < 1e-12:
                    if abs(offset) > radius:
                        break
                else:
                    t0, t1 = sorted(((-radius-offset)/speed, (radius-offset)/speed))
                    lo, hi = max(lo, t0), min(hi, t1)
                    if lo > hi:
                        break
            else:
                return True
    return False
