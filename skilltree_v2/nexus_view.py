"""Artwork-backed live Skilltree v2 editor. Coordinates follow the game art."""
from functools import lru_cache
from collections import OrderedDict
from pathlib import Path
import time

import pygame

from animated_gif import AnimatedGifBackground
from .arena_view import ArenaSkillView, BG, PANEL, TEXT, MUTED, EDGE, font, wrap


ROOT = Path(__file__).resolve().parents[1] / "skilltree_2"
STILLS = ROOT / "Corridor_Slayer_Skilltree" / "Spiel"
GIFS = ROOT / "Skilltree_Animationen" / "Spiel"
OVERVIEW = ROOT / "NEXUS_Skilltree_V3.gif"
OVERVIEW_STILL = ROOT / "skill_tree_all_paths.png"
ART_NAMES = ("Arsenal", "Drohnenkommando", "Bastion", "Kommandant", "Logistik", "Ueberleben")
BRANCH_TREES = ("Arsenal", "Drohnenkommando", "Bastion", "Kommandant", "Logistik", "Überleben")
ART_ACCENTS = ((255, 75, 171), (191, 108, 255), (69, 220, 247),
               (80, 175, 255), (255, 179, 69), (91, 233, 142))
FONT_PATH = ROOT / "Corridor_Slayer_Skilltree" / "Schrift" / "BarlowCondensed_700Bold.ttf"

# Coordinates are measured on the 1200 x 675 previews. The right-hand
# branches have the same arrangement shifted to the left of the artwork.
OVERVIEW_AREAS = ((35, 75, 475, 185), (35, 265, 475, 145),
                  (35, 420, 475, 180), (690, 75, 475, 185),
                  (690, 265, 475, 145), (690, 420, 475, 180))
NODE_ROWS = (188, 337, 484)
LABEL_ROWS = (257, 405, 554)
STATES = {
    "locked": ("Gesperrt", (137, 147, 168)),
    "available": ("Erreichbar", (105, 235, 160)),
    "draft": ("Entwurf", (232, 127, 255)),
    "learned": ("Gelernt", (98, 212, 255)),
}


def node_positions(tree_index):
    """IDs follow the three paths in each row, then the shared capstone."""
    xs = (411, 611, 811, 1034) if tree_index < 3 else (153, 353, 552, 775)
    return tuple((xs[col], NODE_ROWS[row], xs[col], LABEL_ROWS[row])
                 for row in range(3) for col in range(3)) + ((xs[3], 337, xs[3], 447),)


def art_skills(catalog, tree_index):
    """Return catalog skills in the order of the visible artwork nodes."""
    skills = sorted(catalog.tree_skills(BRANCH_TREES[tree_index]),
                    key=lambda skill: (skill.tier, skill.id))
    return tuple(skills[i] for i in (0, 3, 6, 1, 4, 7, 2, 5, 8, 9))


@lru_cache(maxsize=48)
def art_font(size):
    if FONT_PATH.is_file():
        return pygame.font.Font(str(FONT_PATH), size)
    return font(size)


@lru_cache(maxsize=12)
def _edge_shade(width, height, bottom=False):
    """Keep the edge controls readable while the artwork continues behind them."""
    shade = pygame.Surface((width, height), pygame.SRCALPHA)
    for row in range(height):
        distance = (height - 1 - row if bottom else row) / max(1, height - 1)
        alpha = (205 - 45 * distance / .6 if distance <= .6
                 else 160 * (1 - distance) / .4)
        pygame.draw.line(shade, (7, 10, 23, round(alpha)), (0, row), (width, row))
    return shade


class NexusSkillView(ArenaSkillView):
    """Live editor with a spatial overview and stable, artwork-aligned hit areas."""

    PLAYBACK_CACHE_SIZE = 3

    def __init__(self, editor):
        super().__init__(editor)
        self.branch = None
        self.detail_open = False
        self._playback = None
        self._playbacks = OrderedDict()
        self._still = None
        self._still_path = None
        self._still_scaled = None
        self._still_size = None
        self._canvas_size = None
        self._asset_path = None
        self._started = time.monotonic()
        self._base = None
        self._transition = None
        self._transition_source = None

    def close(self):
        for playback in self._playbacks.values():
            playback.close()
        self._playbacks.clear()
        self._playback = None

    def _change_art(self):
        self._playback = None
        if self.reduced:
            self.close()
        self._still = self._still_scaled = self._still_size = None
        if self.branch is None:
            path, self._still_path = OVERVIEW, OVERVIEW_STILL
        else:
            name = ART_NAMES[self.branch]
            path, self._still_path = GIFS / (name + "_Spiel.gif"), STILLS / (name + "_Spiel.png")
        packed = path.with_suffix(".bgpack")
        self._asset_path = packed if packed.is_file() else path
        self._started = time.monotonic()
        if not self.reduced:
            self._start_playback()

    def _start_playback(self):
        size = self._canvas_size
        target = size if size and size[0] <= 1920 and size[1] <= 1080 else None
        key = self._asset_path
        if key in self._playbacks:
            self._playback = self._playbacks.pop(key)
            self._playbacks[key] = self._playback
            return
        try:
            if key.suffix == ".bgpack":
                from animated_gif import PackedGif
                self.close()
                self._playback = PackedGif(key)
                self._playbacks[key] = self._playback
                return
            self._playback = AnimatedGifBackground.load_buffered(
                self._asset_path, max_size=(1920, 1080), target_size=target)
            self._playbacks[key] = self._playback
            while len(self._playbacks) > self.PLAYBACK_CACHE_SIZE:
                # Keep the overview available when the player returns from a branch.
                victim = next(k for k in self._playbacks if k != OVERVIEW and k != key)
                self._playbacks.pop(victim).close()
        except (OSError, ValueError):
            self._playback = None

    def _art(self, size, now):
        if self._still_path is None:
            self._change_art()
        if self._playback:
            if self._playback.error is not None:
                self._playbacks.pop(self._asset_path).close()
                self._playback = None
            else:
                _, frame = self._playback.surface_at(now - self._started, size)
                if frame is not None:
                    return frame
        if self._still is None:
            try:
                self._still = pygame.image.load(str(self._still_path))
            except (OSError, pygame.error):
                self._still = pygame.Surface((1200, 675))
                self._still.fill(BG)
        if self._still_size != size:
            self._still_scaled = pygame.transform.smoothscale(self._still, size)
            self._still_size = size
        return self._still_scaled

    @staticmethod
    def _rect(canvas, x, y, w, h):
        sx, sy = canvas.w / 1200, canvas.h / 675
        return pygame.Rect(round(canvas.x + x*sx), round(canvas.y + y*sy),
                           max(1, round(w*sx)), max(1, round(h*sy)))

    @staticmethod
    def _fit_canvas(w, h):
        # The artwork, its labels and its hit areas share the full viewport.
        return pygame.Rect(0, 0, max(1, w), max(1, h))

    def _state(self, sid):
        committed = dict(self.editor.profile.ranks).get(sid, 0)
        rank = self.editor.draft.get(sid, 0)
        if rank != committed:
            return "draft"
        if committed:
            return "learned"
        return "available" if self.editor.quote(sid).allowed else "locked"

    def _label(self, surface, value, rect, color, size, min_size=9):
        size = max(min_size, size)
        face = art_font(size)
        while size > min_size and (face.size(value)[0] > rect.w or face.get_height() > rect.h):
            size -= 1
            face = art_font(size)
        image = face.render(value, True, color)
        surface.blit(image, image.get_rect(center=rect.center))

    def _nodes(self, surface, canvas):
        skills = art_skills(self.editor.catalog, self.branch)
        for skill, (x, y, lx, ly) in zip(skills, node_positions(self.branch)):
            state = self._state(skill.id)
            label, color = STATES[state]
            radius = 72 if skill.tier == 4 else 49
            ring = self._rect(canvas, x-radius, y-radius, radius*2, radius*2)
            # Follow the octagonal node border without covering the symbol.
            cut = round(ring.w * .27)
            pts = [(ring.left+cut, ring.top), (ring.right-cut, ring.top),
                   (ring.right, ring.top+cut), (ring.right, ring.bottom-cut),
                   (ring.right-cut, ring.bottom), (ring.left+cut, ring.bottom),
                   (ring.left, ring.bottom-cut), (ring.left, ring.top+cut)]
            pygame.draw.lines(surface, color, True, pts, 2 if self.editor.selected == skill.id
                              and self.detail_open else 1)
            plate = self._rect(canvas, lx-94, ly-15, 188, 30)
            self._label(surface, skill.name, plate, TEXT, round(canvas.w*.018))
            rank = self.editor.draft.get(skill.id, 0)
            badge = self._rect(canvas, x+radius-38, y-radius-5, 43, 23)
            pygame.draw.rect(surface, BG, badge, border_radius=4)
            pygame.draw.rect(surface, color, badge, 1, border_radius=4)
            self._label(surface, f"{rank}/{skill.max_rank}", badge, color, round(canvas.w*.014))
            hit = self._rect(canvas, x-(78 if skill.tier == 4 else 96),
                             y-radius-6, 156 if skill.tier == 4 else 192,
                             ly+18-(y-radius-6))
            self.buttons["v2_node_"+skill.id] = hit

    def _overview(self, surface, canvas):
        for i, area in enumerate(OVERVIEW_AREAS):
            self.buttons["v2_tree_"+str(i)] = self._rect(canvas, *area)

    def _zoom(self, surface, canvas, now):
        if not self._transition:
            return
        started, branch, direction = self._transition
        t = min(1.0, max(0.0, (now-started)/.48))
        if t >= 1 or self.reduced or self._transition_source is None:
            self._transition = self._transition_source = None
            return
        t = t*t*(3-2*t)
        source = self._transition_source
        overview = source if direction == "in" else self._base
        amount = t if direction == "in" else 1-t
        zoom = 1 + 1.5*amount
        area = OVERVIEW_AREAS[branch]
        cx, cy = area[0]+area[2]/2, area[1]+area[3]/2
        sw, sh = overview.get_size()
        cw, ch = max(1, round(sw/zoom)), max(1, round(sh/zoom))
        center = (sw*(.5+(cx/1200-.5)*amount), sh*(.5+(cy/675-.5)*amount))
        crop = pygame.Rect(0, 0, cw, ch)
        crop.center = (round(center[0]), round(center[1]))
        crop.clamp_ip(overview.get_rect())
        surface.blit(pygame.transform.smoothscale(overview.subsurface(crop), canvas.size), canvas)
        alpha = max(0, (t-.45)/.55) if direction == "in" else max(0, 1-t/.55)
        if alpha:
            overlay = (self._base if direction == "in" else source).copy()
            overlay = pygame.transform.smoothscale(overlay, canvas.size)
            overlay.set_alpha(round(255*alpha))
            surface.blit(overlay, canvas)

    def _modal(self, surface, canvas, preview):
        self.buttons = {k: v for k, v in self.buttons.items() if not k.startswith("v2_node_")}
        shade = pygame.Surface(canvas.size, pygame.SRCALPHA)
        shade.fill((5, 8, 18, 115))
        surface.blit(shade, canvas)
        rect = pygame.Rect(0, 0, max(200, round(canvas.w*.55)), max(180, round(canvas.h*.80)))
        rect.center = canvas.center
        accent = ART_ACCENTS[self.branch]
        pygame.draw.rect(surface, PANEL, rect, border_radius=10)
        pygame.draw.rect(surface, accent, rect, 2, border_radius=10)
        self._button(surface, "close_detail", (rect.right-88, rect.y+5, 82, 27), "Schließen", EDGE)
        state, color = STATES[self._state(self.editor.selected)]
        self._text(surface, state, (rect.x+12, rect.y+8), 16, color)
        e = self.editor
        skill = e.catalog.skills[e.selected]
        rank, quote = e.draft.get(skill.id, 0), e.quote(skill.id)
        title = f"{skill.id}  ·  {skill.name}  ·  {rank}/{skill.max_rank}"
        self._label(surface, title, pygame.Rect(rect.x+10, rect.y+33, rect.w-20, 32),
                    TEXT, min(25, max(16, rect.w//25)), 12)
        pygame.draw.line(surface, EDGE, (rect.x+12, rect.y+68), (rect.right-12, rect.y+68))
        bar = pygame.Rect(rect.x+12, rect.bottom-43, rect.w-24, 35)
        half = (bar.w-6)//2
        self._button(surface, "minus", (bar.x, bar.y, half, bar.h), "− Rang")
        self._button(surface, "plus", (bar.x+half+6, bar.y, half, bar.h),
                     "+ Rang", accent, quote.allowed)
        area = pygame.Rect(rect.x+12, rect.y+75, rect.w-49, max(1, bar.y-rect.y-82))
        for key, y, label in (("up", area.y, "▲"), ("down", area.bottom-28, "▼")):
            self._button(surface, key, (area.right+5, y, 28, 28), label)
        lines = [(f"Nächster Rang {quote.rank}  ·  {quote.cost} SP" if quote.cost
                  else "Maximaler Rang erreicht", TEXT, 18)]
        for label, have, need in e.requirements(skill.id):
            lines.append((f"{'Erfüllt' if have >= need else 'Fehlt'}  ·  {label}: {have}/{need}",
                          STATES["available"][1] if have >= need else (255, 139, 128), 16))
        if quote.allowed:
            lines.append(("Kampfvorschau", accent, 18))
            for line in preview(e.draft, e.candidate(skill.id), skill):
                lines.append((line, TEXT, 16))
        lines.append((skill.concept.get("Wirkung je Rang / Formel", ""), MUTED, 16))
        if e.message:
            lines.append((e.message, accent, 16))
        rendered = [(part, col, size) for line, col, size in lines
                    for part in wrap(line, font(size), area.w)]
        heights = [font(size).get_linesize()+3 for _, _, size in rendered]
        self.max_scroll = max(0, sum(heights)-area.h)
        e.scroll = min(e.scroll, self.max_scroll)
        clip = surface.get_clip()
        surface.set_clip(area)
        y = area.y-e.scroll
        for (line, col, size), height in zip(rendered, heights):
            if y+height > area.y and y < area.bottom:
                self._text(surface, line, (area.x, y), size, col)
            y += height
        surface.set_clip(clip)

    def draw(self, surface, preview):
        now = time.monotonic()
        w, h = surface.get_size()
        surface.fill(BG)
        self.buttons = {}
        canvas = self._fit_canvas(w, h)
        if self._canvas_size != canvas.size:
            self._canvas_size = canvas.size
            if self._playback:
                # Preserve the animation clock when the window changes size.
                self.close()
                self._start_playback()
        base = self._art(canvas.size, now)
        surface.blit(base, canvas)
        self._base = base.copy() if self._transition else base
        self._zoom(surface, canvas, now)
        shade_height = min(62, max(1, h // 4))
        surface.blit(_edge_shade(w, shade_height), (0, 0))
        surface.blit(_edge_shade(w, shade_height, True), (0, h-shade_height))
        if not self._transition:
            if self.branch is None:
                self._overview(surface, canvas)
            else:
                self._nodes(surface, canvas)
        accent = ART_ACCENTS[self.branch] if self.branch is not None else (255, 190, 75)
        title = "NEXUS" if self.branch is None else BRANCH_TREES[self.branch]
        self._text(surface, title, (10, 7), 20, accent)
        info = f"Frei {self.editor.free}/{self.editor.budget} SP  ·  Data Cores {self.editor.wallet}"
        if self.branch is None:
            info += "  ·  Bereich wählen"
        if self.editor.dirty:
            info += "  ·  Entwurf offen"
        self._text(surface, info, (max(150, w//3), 9), 15, TEXT)
        self._button(surface, "back", (w-115, 4, 109, 34),
                     "Zur Übersicht" if self.branch is not None else "Zurück", EDGE)
        fy = h-43
        button_w = min(118, max(72, (w-340)//4))
        x = 6
        for key, label in (("apply", "Übernehmen"), ("discard", "Verwerfen"),
                           ("reset", "Reset"), ("reduced", "FX: "+("reduziert" if self.reduced else "normal"))):
            self._button(surface, key, (x, fy, button_w, 37), label,
                         accent if key == "apply" else EDGE, key == "apply" and self.editor.dirty)
            x += button_w+4
        if self.branch is not None:
            for label, color in STATES.values():
                size = font(14).size(label)[0]+18
                if x+size > w:
                    break
                pygame.draw.circle(surface, color, (x+5, fy+18), 4)
                self._text(surface, label, (x+11, fy+9), 14, color)
                x += size+5
        if self.detail_open and self.branch is not None:
            self._modal(surface, canvas, preview)
        if self.editor.confirm_reset:
            self.buttons = {}
            box = pygame.Rect(0, 0, min(360, w-16), 110)
            box.center = (w//2, h//2)
            pygame.draw.rect(surface, PANEL, box, border_radius=9)
            fee = self.editor.service.reset_fee(self.editor.spent(dict(self.editor.profile.ranks)))
            self._text(surface, f"Ränge zurücksetzen? ({fee} Data Cores)", (box.x+8, box.y+10), 14)
            self._button(surface, "reset_yes", (box.x+8, box.bottom-38, box.w//2-12, 30), "Bestätigen", accent)
            self._button(surface, "reset_no", (box.centerx+4, box.bottom-38, box.w//2-12, 30), "Abbrechen")
        return self.buttons

    def action(self, key):
        if key.startswith("tree_"):
            index = int(key[5:])
            if 0 <= index < 6:
                self._transition_source = self._base.copy() if self._base else None
                self._transition = (time.monotonic(), index, "in")
                self.branch, self.detail_open = index, False
                self.editor.select_tree(BRANCH_TREES[index])
                self._change_art()
            return None
        if key.startswith("node_"):
            self.editor.select(key[5:])
            self.detail_open = True
            return None
        if key == "close_detail":
            self.detail_open = False
            return None
        if key == "back" and self.branch is not None:
            self._transition_source = self._base.copy() if self._base else None
            self._transition = (time.monotonic(), self.branch, "out")
            self.branch, self.detail_open = None, False
            self._change_art()
            return None
        if key == "reduced":
            self.reduced = not self.reduced
            self._transition = self._transition_source = None
            self._change_art()
            return "effects"
        if key in ("apply", "discard"):
            self.detail_open = False
        if key == "back":
            self.close()
            return "back"
        return super().action(key)
