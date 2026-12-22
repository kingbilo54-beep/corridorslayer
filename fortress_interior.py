"""Perspective 2D artwork for the Fortress interior and its three rooms."""
import math
import os
from collections import OrderedDict
import pygame

ROOMS = ("command", "lab", "production")
ACCENTS = {"reactor_chamber": (237, 114, 255), "defense_center": (255, 117, 129), "command": (74, 224, 255), "lab": (196, 114, 255),
           "production": (94, 255, 176)}


# Imported room illustrations are the visual source for the deck navigation.
# The three gameplay rooms map to their existing upgrade systems; the other
# five locations remain navigational spaces with no additional mechanics.
LOCATION_ORDER = (
    "command", "lab", "production", "hangar_deck", "navigation_center",
    "defense_center", "crew_quarters", "reactor_chamber",
)
LOCATIONS = {
    "central_corridor": {
        "label": "Zentraler Korridor", "path": "central_corridor/01_Central_Corridor.png",
        "room_id": None, "accent": (74, 224, 255),
        "embedded_labels": ("top",),
    },
    "central_junction": {
        "label": "Zentrale Junction", "path": "central_junction/02_Central_Junction.png",
        "room_id": None, "accent": (74, 224, 255),
        "embedded_labels": ("top",),
    },
    "command": {
        "label": "Kommandozentrale", "paths": tuple(
            f"command_center/command_center_{stage}.png" for stage in range(1, 5)),
        "room_id": "command", "accent": ACCENTS["command"],
    },
    "lab": {
        "label": "Forschungslabor", "paths": tuple(
            f"research_lab/research_lab_{stage}.png" for stage in range(1, 5)),
        "room_id": "lab", "accent": ACCENTS["lab"],
    },
    "production": {
        "label": "Fertigungsbucht", "paths": tuple(
            f"manufacturing/Manufacturing_Bay_Stage_{stage}.png"
            for stage in range(1, 5)),
        "room_id": "production", "accent": ACCENTS["production"],
    },
    "reactor_chamber": {
        "label": "Reaktorkammer",
        "paths": tuple(f"reactro_chamber/Reactor_Chamber_Stage_{n}.png" for n in range(1, 5)),
        "room_id": "reactor_chamber", "accent": (237, 114, 255),
        "embedded_labels": ("top",),
    },
    "hangar_deck": {
        "label": "Hangardeck", "path": "hangar_deck/07_Hangar_Deck.png",
        "room_id": None, "accent": (255, 184, 96),
        "embedded_labels": ("top", "bottom"),
    },
    "navigation_center": {
        "label": "Navigation",
        "paths": tuple(f"navigation_center/Navigation_Center_Stage_{n}.png" for n in range(1, 5)),
        "room_id": "navigation_center", "accent": (95, 220, 255),
        "embedded_labels": ("top", "bottom"),
    },
    "defense_center": {
        "label": "Verteidigungsleitstand",
        "paths": tuple(f"defense_center/Defense_Center_Stage_{n}.png" for n in range(1, 5)),
        "room_id": "defense_center", "accent": (255, 117, 129),
        "embedded_labels": ("top", "bottom"),
    },
    "crew_quarters": {
        "label": "Mannschaftsquartier", "path": "crew_quarters/10_Crew_Quarters.png",
        "room_id": "crew_quarters", "accent": (158, 199, 255),
        "embedded_labels": ("top", "bottom"),
    },
}
_ASSET_ROOT = os.path.join(os.path.dirname(__file__), "ship_interiors_10_pngs")
_LOCATION_IMAGES = OrderedDict()
_LOCATION_SIZES = {}
_LOCATION_IMAGE_LIMIT = 4
_SCALED_IMAGES = OrderedDict()
_SCALED_IMAGE_LIMIT = 12


def _location_stage(location_id, level):
    info = LOCATIONS[location_id]
    paths = info.get("paths")
    return max(0, min(len(paths) - 1, int(level))) if paths else 0


def _location_key(location_id, level):
    return (location_id, _location_stage(location_id, level))


def location_image(location_id, level=0):
    """Load one deck illustration or the matching existing upgrade stage."""
    if location_id not in LOCATIONS:
        return None
    key = _location_key(location_id, level)
    image = _LOCATION_IMAGES.get(key)
    if image is not None:
        _LOCATION_IMAGES.move_to_end(key)
        return image
    info = LOCATIONS[location_id]
    paths = info.get("paths")
    relative_path = paths[key[1]] if paths else info["path"]
    path = os.path.join(_ASSET_ROOT, relative_path)
    try:
        image = pygame.image.load(path).convert_alpha()
    except (OSError, pygame.error):
        image = None
    if image is not None:
        _LOCATION_SIZES[key] = image.get_size()
    _LOCATION_IMAGES[key] = image
    while len(_LOCATION_IMAGES) > _LOCATION_IMAGE_LIMIT:
        _LOCATION_IMAGES.popitem(last=False)
    return image


def _location_size(location_id, level=0):
    key = _location_key(location_id, level)
    size = _LOCATION_SIZES.get(key)
    if size is not None:
        return size
    image = location_image(location_id, level)
    return image.get_size() if image is not None else None


def _scaled_location(location_id, size, level=0):
    stage = _location_stage(location_id, level)
    key = (location_id, stage, tuple(size))
    scaled = _SCALED_IMAGES.get(key)
    if scaled is not None:
        _SCALED_IMAGES.move_to_end(key)
        return scaled
    image = location_image(location_id, level)
    if image is None:
        return None
    scaled = pygame.transform.smoothscale(image, size)
    _SCALED_IMAGES[key] = scaled
    while len(_SCALED_IMAGES) > _SCALED_IMAGE_LIMIT:
        _SCALED_IMAGES.popitem(last=False)
    return scaled


def _fit_rect(source_size, bounds):
    """Fit artwork inside bounds without stretching or cropping its title art."""
    sw, sh = source_size
    scale = min(bounds.width / max(1, sw), bounds.height / max(1, sh))
    width, height = max(1, round(sw * scale)), max(1, round(sh * scale))
    return pygame.Rect(bounds.centerx - width // 2, bounds.centery - height // 2,
                       width, height)


def _mask_embedded_labels(surface, destination, location_id, compact=False):
    info = LOCATIONS[location_id]
    labels = info.get("embedded_labels", ())
    if not labels:
        return
    accent = info["accent"]
    strip_h = max(8, round(destination.height * (0.16 if compact else 0.12)))
    for edge in labels:
        y = destination.top if edge == "top" else destination.bottom - strip_h
        strip = pygame.Rect(destination.left, y, destination.width, strip_h)
        pygame.draw.rect(surface, (3, 10, 19), strip)
        pygame.draw.line(surface, (*accent, 180),
                         (strip.left, strip.bottom - 1),
                         (strip.right, strip.bottom - 1), 1)


def draw_location_art(surface, location_id, level=0):
    """Draw an interior illustration as a framed, aspect-preserving scene."""
    width, height = surface.get_size()
    surface.fill((3, 8, 15))
    source_size = _location_size(location_id, level)
    if source_size is None:
        return None
    bounds = pygame.Rect(round(width * .035), round(height * .105),
                         round(width * .93), round(height * .78))
    destination = _fit_rect(source_size, bounds)
    scaled = _scaled_location(location_id, destination.size, level)
    if scaled is None:
        return None
    surface.blit(scaled, destination)
    _mask_embedded_labels(surface, destination, location_id)
    return destination


def draw_location_card(surface, rect, location_id, selected=False, level=0,
                       hovered=False):
    """Draw a compact room-art card; the caller owns its localized caption."""
    info = LOCATIONS[location_id]
    accent = info["accent"]
    panel = pygame.Surface(rect.size, pygame.SRCALPHA)
    panel.fill((4, 12, 22, 238))
    pygame.draw.rect(panel, (*accent, 245 if selected else (205 if hovered else 130)),
                     panel.get_rect(), max(1, round(rect.height * .009)),
                     border_radius=max(3, round(rect.height * .055)))
    surface.blit(panel, rect.topleft)
    footer_h = max(24, round(rect.height * .25))
    image_bounds = pygame.Rect(rect.x + 5, rect.y + 5,
                               max(1, rect.width - 10),
                               max(1, rect.height - footer_h - 8))
    source_size = _location_size(location_id, level)
    if source_size is not None:
        destination = _fit_rect(source_size, image_bounds)
        scaled = _scaled_location(location_id, destination.size, level)
        if scaled is not None:
            surface.blit(scaled, destination)
            _mask_embedded_labels(surface, destination, location_id, compact=True)
    pygame.draw.line(surface, (*accent, 220 if selected or hovered else 150),
                     (rect.x + 7, rect.bottom - footer_h),
                     (rect.right - 7, rect.bottom - footer_h), 1)
    return pygame.Rect(rect.x + 8, rect.bottom - footer_h + 2,
                       rect.width - 16, footer_h - 4)

def corridor_hotspots(width, height):
    """Clickable apertures over the three architectural room portals."""
    scale = min(width / 960.0, height / 540.0)
    cy = int(height * 0.50)
    half_w = int(width * 0.125)
    half_h = int(height * 0.235)
    centers = (int(width * 0.18), int(width * 0.50), int(width * 0.82))
    return {room: pygame.Rect(cx - half_w, cy - half_h, half_w * 2, half_h * 2)
            for room, cx in zip(ROOMS, centers)}


def _line(surface, color, a, b, scale, width=1):
    pygame.draw.line(surface, color, tuple(map(int, a)), tuple(map(int, b)),
                     max(1, int(width * scale)))


def _draw_panel(surface, rect, accent, fill=(5, 16, 29, 238)):
    layer = pygame.Surface(rect.size, pygame.SRCALPHA)
    layer.fill(fill)
    pygame.draw.rect(layer, (*accent, 180), layer.get_rect(), 1,
                     border_radius=max(2, rect.height // 9))
    surface.blit(layer, rect.topleft)


def _draw_console(surface, rect, accent, level, variant=0):
    pygame.draw.polygon(surface, (6, 18, 30), rect)
    pygame.draw.polygon(surface, (*accent, 230), rect, 2)
    x0, y0 = rect[0]
    x1, y1 = rect[1]
    x2, y2 = rect[2]
    x3, y3 = rect[3]
    for i in range(1, 5):
        t = i / 5.0
        xa = x0 + (x1 - x0) * t; ya = y0 + (y1 - y0) * t
        xb = x3 + (x2 - x3) * t; yb = y3 + (y2 - y3) * t
        _line(surface, (24, 58, 76), (xa, ya), (xb, yb), 1.0)
    glow = max(1, int(level))
    for i in range(glow):
        yy = int(y0 + (i + 1) * (y3 - y0) / (glow + 1))
        _line(surface, accent, (x0 + 8, yy), (x1 - 8, yy), 1.0)
    if variant % 2 == 0:
        pygame.draw.circle(surface, accent, (int((x0 + x1 + x2 + x3) / 4),
                                              int((y0 + y1 + y2 + y3) / 4)), 4, 1)


def _draw_room_props(surface, room, bounds, level, phase, scale):
    x, y, w, h = bounds
    accent = ACCENTS[room]
    cx, cy = x + w // 2, y + h // 2
    # Rear bulkhead panels, light strips, conduit runs, and visible floor gear.
    for side in (-1, 1):
        sx = cx + side * int(w * .36)
        pygame.draw.polygon(surface, (13, 30, 43), [
            (sx, y + h * .12), (sx + side * w * .10, y + h * .20),
            (sx + side * w * .10, y + h * .67), (sx, y + h * .73)])
        pygame.draw.line(surface, (44, 91, 112), (int(sx), int(y+h*.22)),
                         (int(sx), int(y+h*.68)), max(1, int(scale*2)))
        pygame.draw.circle(surface, accent, (int(sx), int(y+h*.25)),
                           max(2, int(3*scale)))
    if room == "command":
        # Navigation screen wall and a projecting holographic star-table.
        for i in range(3):
            sw, sh = int(w*.19), int(h*.17)
            sx = int(cx - sw*1.65 + i*sw*1.18)
            sr = pygame.Rect(sx, int(y+h*.22), sw, sh)
            _draw_panel(surface, sr, accent, (3, 18, 34, 235))
            for j in range(3):
                pygame.draw.line(surface, (35, 101, 130),
                    (sr.x+6, sr.y+8+j*max(4,sh//4)),
                    (sr.right-6, sr.y+8+j*max(4,sh//4)), 1)
            pygame.draw.circle(surface, accent, sr.center, max(3, int(8*scale)), 1)
        table = pygame.Rect(int(cx-w*.27), int(y+h*.51), int(w*.54), int(h*.22))
        pygame.draw.ellipse(surface, (6, 28, 44), table)
        pygame.draw.ellipse(surface, accent, table, max(1,int(scale*2)))
        pygame.draw.ellipse(surface, (50, 180, 214), table.inflate(-int(w*.14),-int(h*.07)),1)
        for i in range(5 + level):
            ang = phase*.18 + math.tau*i/(5+level)
            px = cx + math.cos(ang)*w*.19
            py = y+h*.62 + math.sin(ang)*h*.07
            pygame.draw.circle(surface, (196, 245, 255), (int(px),int(py)), max(1,int(2*scale)))
        pygame.draw.line(surface,(33,91,115),(cx,y+h*.70),(cx,y+h*.82),max(1,int(3*scale)))
    elif room == "lab":
        # Containment cradle, glass tube, scanning rings, and side instruments.
        tube = pygame.Rect(int(cx-w*.16), int(y+h*.25), int(w*.32), int(h*.43))
        pygame.draw.ellipse(surface,(8,22,39),tube)
        pygame.draw.rect(surface,(9,24,44),(tube.x,tube.y+tube.w//2,tube.w,tube.h-tube.w))
        pygame.draw.ellipse(surface,(103,221,255),tube, max(1,int(2*scale)))
        pygame.draw.rect(surface,(115,202,240),(tube.x,tube.y+tube.w//2,tube.w,tube.h-tube.w),max(1,int(2*scale)))
        pygame.draw.ellipse(surface,(125,228,255),(tube.x,tube.bottom-tube.w//2,tube.w,tube.w),max(1,int(2*scale)))
        pulse = .5+.5*math.sin(phase*1.8)
        pygame.draw.circle(surface,(172,108,255),(cx,cy),max(4,int((14+5*pulse)*scale)))
        pygame.draw.circle(surface,(210,236,255),(cx,cy),max(2,int(5*scale)))
        for i in range(1+level):
            rr=int((24+i*12)*scale)
            pygame.draw.ellipse(surface,(74,142,207),(cx-rr,cy-rr//2,cx+rr-(cx-rr),rr),1)
        for side in (-1,1):
            bx=cx+side*int(w*.28)
            pygame.draw.rect(surface,(12,36,55),(bx-6,int(y+h*.43),12,int(h*.24)))
            pygame.draw.line(surface,accent,(bx,int(y+h*.45)),(bx,int(y+h*.67)),max(1,int(2*scale)))
    else:
        # Fabricator press, segmented gantry, repair-cell tray and armatures.
        gantry = pygame.Rect(int(cx-w*.31),int(y+h*.25),int(w*.62),int(h*.12))
        pygame.draw.rect(surface,(18,43,56),gantry,border_radius=max(2,int(5*scale)))
        pygame.draw.rect(surface,accent,gantry,max(1,int(2*scale)),border_radius=max(2,int(5*scale)))
        for side in (-1,1):
            gx=cx+side*int(w*.25)
            pygame.draw.rect(surface,(25,55,72),(gx-int(5*scale),int(y+h*.33),int(10*scale),int(h*.31)))
            pygame.draw.line(surface,(121,190,205),(gx,int(y+h*.34)),(gx,int(y+h*.63)),max(1,int(2*scale)))
        pygame.draw.rect(surface,(13,29,43),(cx-int(w*.18),int(y+h*.61),int(w*.36),int(h*.15)))
        pygame.draw.rect(surface,accent,(cx-int(w*.18),int(y+h*.61),int(w*.36),int(h*.15)),1)
        for i in range(min(6,2+level*2)):
            bx=cx-int(w*.13)+i*int(w*.052)
            cell=pygame.Rect(bx,int(y+h*.65),max(4,int(w*.035)),int(h*.07))
            pygame.draw.rect(surface,(34,108,112),cell)
            pygame.draw.rect(surface,accent,cell,1)
        for side in (-1,1):
            pygame.draw.line(surface,(118,151,164),(cx+side*int(w*.25),int(y+h*.48)),
                             (cx+side*int(w*.14),int(y+h*.61)),max(1,int(3*scale)))
    # Level lights brighten the machinery without changing room geometry.
    for i in range(3):
        col = accent if i < level else (39, 61, 72)
        pygame.draw.circle(surface,col,(int(x+w*.16+i*w*.08),int(y+h*.84)),max(2,int(3*scale)))


def draw_corridor(surface, elapsed, selected_room, room_levels):
    """Draw the imported junction scene, with procedural fallback."""
    if draw_location_art(surface, "central_junction") is not None:
        return {}
    width,height=surface.get_size(); scale=min(width/960.0,height/540.0)
    vx,vy=width*.50,height*.28
    surface.fill((4,9,17))
    # Ceiling, side bulkheads and receding floor are separate perspective planes.
    pygame.draw.polygon(surface,(8,19,31),[(0,0),(width,0),(vx,vy),(0,height*.48)])
    pygame.draw.polygon(surface,(10,23,36),[(width,0),(width,height*.48),(vx,vy)])
    pygame.draw.polygon(surface,(9,18,28),[(0,height*.48),(vx,vy),(width,height*.48),(width,height),(0,height)])
    pygame.draw.polygon(surface,(13,30,43),[(0,0),(width*.20,0),(vx,vy),(0,height*.48)])
    pygame.draw.polygon(surface,(13,30,43),[(width*.80,0),(width,0),(width,height*.48),(vx,vy)])
    # Structural ribs and conduit rails converge at the corridor vanishing point.
    for t in (.16,.31,.48,.66,.84):
        yy=height*t; half=width*(.03+.42*(t-.16))
        pygame.draw.line(surface,(28,61,77),(vx-half,yy),(vx+half,yy),max(1,int(scale*2)))
        pygame.draw.line(surface,(20,48,65),(0,yy),(vx-half,yy),1)
        pygame.draw.line(surface,(20,48,65),(width,yy),(vx+half,yy),1)
    for edge in (.10,.19,.81,.90):
        pygame.draw.line(surface,(25,73,91),(width*edge,0),(vx+(width*edge-vx)*.35,height*.49),max(1,int(2*scale)))
    pygame.draw.polygon(surface,(15,38,53),[(vx-width*.08,vy),(vx+width*.08,vy),(width*.88,height),(width*.12,height)])
    for k in range(-4,5):
        endx=vx+k*width*.018
        pygame.draw.line(surface,(28,67,84),(endx,vy),(width*.5+k*width*.11,height),max(1,int(scale)))
    for t in (.46,.58,.72,.88):
        yy=height*t; hw=width*(.05+(t-.46)*.78)
        pygame.draw.line(surface,(22,57,73),(vx-hw,yy),(vx+hw,yy),max(1,int(scale)))
    # Wall light runs and floor guide lights.
    for side in (-1,1):
        for i in range(4):
            t=.23+i*.15; px=vx+side*width*(.12+i*.11)
            pygame.draw.line(surface,(23,105,131),(int(px),int(height*t)),
                             (int(px+side*width*.035),int(height*t)),max(1,int(2*scale)))
        for i in range(8):
            t=.40+i*.07; px=vx+side*width*(.03+(t-.40)*.78)
            pygame.draw.circle(surface,(58,218,237),(int(px),int(height*t)),max(1,int(2*scale)))
    centers=(int(width*.18),int(width*.50),int(width*.82))
    portals={}
    for room,cx in zip(ROOMS,centers):
        accent=ACCENTS[room]; level=int(room_levels.get(room,0))
        top=int(height*.285); bottom=int(height*.735)
        bw=int(width*.13); topw=int(bw*.66)
        outer=[(cx-topw,top),(cx+topw,top),(cx+bw,bottom),(cx-bw,bottom)]
        inner=[(cx-int(topw*.79),top+int(height*.025)),(cx+int(topw*.79),top+int(height*.025)),
               (cx+int(bw*.83),bottom-int(height*.02)),(cx-int(bw*.83),bottom-int(height*.02))]
        shadow=[(cx-bw-int(8*scale),bottom),(cx+bw+int(8*scale),bottom),
                (cx+bw+int(30*scale),bottom+int(13*scale)),(cx-bw-int(30*scale),bottom+int(13*scale))]
        pygame.draw.polygon(surface,(2,6,12),shadow)
        pygame.draw.polygon(surface,(24,51,67),outer)
        pygame.draw.polygon(surface,accent if room==selected_room else (42,94,112),outer,max(1,int(2*scale)))
        pygame.draw.polygon(surface,(3,11,20),inner)
        ix,iy=inner[0]; iw=inner[1][0]-ix; ih=bottom-top
        prop_bounds=(ix+int(iw*.08),top+int(height*.045),int(iw*.84),int(ih*.88))
        _draw_room_props(surface,room,prop_bounds,max(1,level),elapsed,scale)
        # Portal jambs, ceiling lamps, and rank lights make each bay read as built space.
        pygame.draw.line(surface,(102,166,183),outer[0],outer[3],max(1,int(2*scale)))
        pygame.draw.line(surface,(102,166,183),outer[1],outer[2],max(1,int(2*scale)))
        pygame.draw.line(surface,accent,outer[0],outer[1],max(2,int(3*scale)))
        for i in range(3):
            px=cx+int((i-1)*width*.036)
            pygame.draw.circle(surface,accent if i<level else (34,52,63),
                               (px,bottom+int(5*scale)),max(2,int(3*scale)))
        if room==selected_room:
            # Selected doorway gets paired light pillars, not a card outline.
            for side in (-1,1):
                pygame.draw.line(surface,(*accent,),
                    (cx+side*int(bw*1.08),top+int(height*.02)),
                    (cx+side*int(bw*1.08),bottom-int(height*.01)),max(1,int(2*scale)))
        portals[room]=pygame.Rect(cx-bw,top,bw*2,bottom-top)
    return portals


def _draw_room_art_feedback(surface, destination, room, elapsed):
    """Add small, room-specific status motion over the fixed imported view.

    Draw directly on the existing frame: no camera motion, full-frame overlay
    surface, or per-frame image allocation.
    """
    x, y, w, h = destination
    t = float(elapsed)
    if room == "command":
        # A dim scanner passes over the star table once every few seconds.
        phase = (t * 0.13) % 1.0
        sx = int(x + w * (0.34 + 0.32 * phase))
        sy = int(y + h * 0.60)
        pygame.draw.line(surface, (49, 142, 175), (sx, sy - int(h * .055)),
                         (sx, sy + int(h * .055)), max(1, w // 800))
        pygame.draw.circle(surface, (82, 188, 206), (sx, sy), max(2, w // 300), 1)
    elif room == "lab":
        # Containment field breathes gently; the still art remains the anchor.
        pulse = 0.5 + 0.5 * math.sin(t * 1.35)
        cx, cy = int(x + w * .50), int(y + h * .55)
        rx, ry = max(3, int(w * (.025 + .012 * pulse))), max(3, int(h * .055))
        pygame.draw.ellipse(surface, (102, 117, 207),
                            (cx - rx, cy - ry, rx * 2, ry * 2), 1)
        sweep = (t * 0.16) % 1.0
        scan_y = int(y + h * (.37 + .31 * sweep))
        pygame.draw.line(surface, (92, 163, 195),
                         (int(cx - w * .09), scan_y), (int(cx + w * .09), scan_y), 1)
    elif room == "production":
        # Discrete status lamps and a short moving weld glint, not an ambient
        # particle system. This keeps cost and visual noise low on integrated GPUs.
        cx, cy = int(x + w * .50), int(y + h * .62)
        for index in range(3):
            on = (int(t * 1.6) + index) % 4 != 0
            color = (72, 163, 136) if on else (38, 72, 69)
            px = int(cx + (index - 1) * w * .07)
            pygame.draw.circle(surface, color, (px, cy), max(2, w // 400))
        phase = (t * .22) % 1.0
        spark_x = int(x + w * (.39 + .22 * phase))
        spark_y = int(y + h * .44)
        pygame.draw.line(surface, (156, 142, 91), (spark_x - 2, spark_y),
                         (spark_x + 2, spark_y), 1)


def draw_entered_room(surface, room, level, elapsed):
    """Draw the matching imported room art; retain procedural fallback."""
    location_id = room
    if location_id in ("command", "lab", "production"):
        location_id = room
    destination = (draw_location_art(surface, location_id, level)
                   if location_id in LOCATIONS else None)
    if destination is not None:
        _draw_room_art_feedback(surface, destination, location_id, elapsed)
        return
    width,height=surface.get_size(); scale=min(width/960.0,height/540.0)
    fallback_room = room if room in ACCENTS else "command"
    accent=ACCENTS[fallback_room]; vx=width*.53; vy=height*.24
    surface.fill((3,8,15))
    # Close-up chamber volume with ceiling ribs, side walls, and a raised deck.
    pygame.draw.polygon(surface,(11,25,38),[(0,0),(width,0),(vx,vy),(0,height*.55)])
    pygame.draw.polygon(surface,(8,20,32),[(width,0),(width,height*.55),(vx,vy)])
    pygame.draw.polygon(surface,(8,17,27),[(0,height*.55),(vx,vy),(width,height*.55),(width,height),(0,height)])
    pygame.draw.polygon(surface,(14,33,47),[(0,0),(width*.16,0),(vx,vy),(0,height*.55)])
    pygame.draw.polygon(surface,(14,33,47),[(width*.84,0),(width,0),(width,height*.55),(vx,vy)])
    for t in (.15,.27,.42,.59):
        y=height*t; hw=width*(.08+t*.42)
        pygame.draw.line(surface,(37,79,98),(vx-hw,y),(vx+hw,y),max(1,int(2*scale)))
    for side in (-1,1):
        for i in range(5):
            px=vx+side*width*(.12+i*.10)
            pygame.draw.line(surface,(26,83,103),(px,height*.12),(vx+(px-vx)*.62,height*.54),max(1,int(2*scale)))
        for i in range(8):
            yy=int(height*(.62+i*.045)); pygame.draw.line(surface,(24,56,71),(0,yy),(width,yy),1)
    # Large central equipment, with visible scale from supports and floor shadow.
    bounds=(int(width*.14),int(height*.16),int(width*.74),int(height*.67))
    _draw_room_props(surface,fallback_room,bounds,max(1,level),elapsed,scale*1.3)
    pygame.draw.ellipse(surface,(4,9,15),(width*.20,height*.75,width*.60,height*.10))
    for side in (-1,1):
        x=width*(.15 if side<0 else .85)
        pygame.draw.line(surface,accent,(x,height*.12),(x,height*.50),max(1,int(2*scale)))
        for i in range(3):
            pygame.draw.circle(surface,accent,(int(x),int(height*(.18+i*.12))),max(2,int(3*scale)))
