"""Responsive, touchable developer-arena skill editor."""
from functools import lru_cache
import pygame

BG = (7, 13, 25)
PANEL = (14, 26, 43)
EDGE = (42, 91, 120)
TEXT = (225, 238, 248)
MUTED = (151, 177, 194)
ACCENTS = ((255, 158, 111), (184, 145, 255), (73, 230, 255),
           (113, 231, 153), (128, 207, 255), (255, 190, 75))


@lru_cache(maxsize=24)
def font(size):
    return pygame.font.SysFont(["segoeui", "arial"], size)


def wrap(text, face, width):
    """Wrap even long German words without drawing outside the panel."""
    lines = []
    text = str(text).translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉ₕ", "0123456789h"))
    for paragraph in text.split("\n"):
        line = ""
        for word in paragraph.split():
            trial = (line + " " + word).strip()
            if line and face.size(trial)[0] > width:
                lines.append(line)
                line = ""
            while face.size(word)[0] > width and len(word) > 1:
                cut = len(word) - 1
                while cut > 1 and face.size(word[:cut] + "-")[0] > width:
                    cut -= 1
                if line:
                    lines.append(line)
                    line = ""
                lines.append(word[:cut] + "-")
                word = word[cut:]
            line = (line + " " + word).strip()
        lines.append(line)
    return lines


class ArenaSkillView:
    def __init__(self, editor):
        self.editor = editor
        self.buttons = {}
        self.max_scroll = 0
        self.reduced = False

    def scroll(self, amount):
        self.editor.scroll = max(0, min(self.max_scroll, self.editor.scroll - int(amount) * 48))

    def _text(self, surface, text, pos, size=16, color=TEXT):
        surface.blit(font(size).render(str(text), True, color), pos)

    def _button(self, surface, key, rect, label, color=EDGE, selected=False, sub=None):
        rect = pygame.Rect(rect)
        if rect.w < 1 or rect.h < 1:
            return
        self.buttons["v2_" + key] = rect
        fill = tuple(min(255, int(c * .22 + b * .78)) for c, b in zip(color, PANEL))
        pygame.draw.rect(surface, fill if selected else PANEL, rect, border_radius=6)
        pygame.draw.rect(surface, color, rect, 2 if selected else 1, border_radius=6)
        width = max(1, rect.w - 8)
        # Fit the whole label and status together. Long names must not lose
        # their last line when the node is shown on a narrow display.
        start_size = 16
        if not sub:
            while start_size > 10 and font(start_size).size(label)[0] > width:
                start_size -= 1
        for size in range(start_size, 8, -1):
            lines = wrap(label, font(size), width)
            sub_size = min(12, size)
            while sub and sub_size > 9 and font(sub_size).size(sub)[0] > width:
                sub_size -= 1
            height = len(lines)*font(size).get_linesize()
            if sub:
                height += font(sub_size).get_linesize()
            if height <= rect.h-4 and (not sub or font(sub_size).size(sub)[0] <= width):
                break
        y = rect.centery - height // 2
        for line in lines:
            image = font(size).render(line, True, TEXT)
            surface.blit(image, image.get_rect(midtop=(rect.centerx, y)))
            y += font(size).get_linesize()
        if sub:
            image = font(sub_size).render(sub, True, color)
            surface.blit(image, image.get_rect(midtop=(rect.centerx, y)))

    def draw(self, surface, preview):
        w, h = surface.get_size()
        if w > 700 and w > h:
            logical = pygame.Surface((640, max(360, round(h*640/w))))
            self._draw_logical(logical, preview)
            sx, sy = w/logical.get_width(), h/logical.get_height()
            surface.blit(pygame.transform.smoothscale(logical, (w, h)), (0, 0))
            self.buttons = {key: pygame.Rect(round(r.x*sx), round(r.y*sy),
                round(r.right*sx)-round(r.x*sx), round(r.bottom*sy)-round(r.y*sy))
                for key, r in self.buttons.items()}
            return self.buttons
        return self._draw_logical(surface, preview)

    def _draw_logical(self, surface, preview):
        e = self.editor
        self.buttons = {}
        surface.fill(BG)
        w, h = surface.get_size()
        pad, gap = 6, 4
        accent = ACCENTS[e.catalog.trees.index(e.tree)]
        live = getattr(e, "live", False)
        self._text(surface, "SKILLTREE" if live else "SKILLTREE V2 · ARENA", (pad, 5), 18, accent)
        if live:
            wallet = f"Data Cores: {getattr(e, 'wallet', 0)}"
            self._text(surface, wallet, (w-82-font(13).size(wallet)[0], 10), 13, TEXT)
        self._button(surface, "back", (w-72, 2, 66, 30), "Zurück")
        y = 35
        cols = 6 if w >= 600 else 3
        tabw = (w - 2*pad - (cols-1)*gap)//cols
        for i, tree in enumerate(e.catalog.trees):
            x = pad + (i % cols)*(tabw+gap)
            ty = y + (i//cols)*40
            self._button(surface, "tree_"+str(i), (x, ty, tabw, 38), tree,
                         ACCENTS[i], tree == e.tree)
        y += ((6+cols-1)//cols)*40 + 2
        self._text(surface, f"Frei {e.free} / {e.budget} SP   ·   {e.tree} {e.spent(tree=e.tree)}/36 SP"
                   + ("   ·   Entwurf" if e.dirty else ""), (pad, y+3), 15)
        if not live:
            self._button(surface, "budget", (w-72, y, 66, 30), "SP-Budget")
        y += 34
        footer = 42
        bottom = h-footer-3
        landscape = w >= 600 and w > h
        graph_w = int(w*.52)-pad if landscape else w-2*pad
        available = bottom-y
        graph_h = available if landscape else min(208, max(144, int(available*.48)))
        graph = pygame.Rect(pad, y, graph_w, graph_h)
        pygame.draw.rect(surface, PANEL, graph, border_radius=7)
        skills = e.catalog.tree_skills(e.tree)
        colw = (graph.w-4*gap)//3
        path_h = 17
        rowh = (graph.h-path_h-5*gap)//4
        for i, path in enumerate(dict.fromkeys(s.path for s in skills if s.tier == 1)):
            label = font(13).render(path, True, MUTED)
            if label.get_width() > colw:
                label = font(12).render(path, True, MUTED)
            surface.blit(label, label.get_rect(midtop=(graph.x+gap+i*(colw+gap)+colw//2, graph.y+2)))
        for i, skill in enumerate(skills):
            if skill.tier == 4:
                rect = pygame.Rect(graph.x+gap, graph.y+path_h+4*gap+3*rowh, graph.w-2*gap, rowh)
            else:
                rect = pygame.Rect(graph.x+gap+((i % 3)*(colw+gap)),
                                   graph.y+path_h+gap+(skill.tier-1)*(rowh+gap), colw, rowh)
            status = e.status(skill.id)
            col = accent if status != "GESPERRT" else MUTED
            if skill.tier < 4:
                pygame.draw.line(surface, EDGE, rect.midbottom,
                                 (rect.centerx, min(graph.bottom-1, rect.bottom+gap)), 1)
            self._button(surface, "node_"+skill.id, rect, skill.name, col,
                         e.selected == skill.id, f"{skill.id} {status} {e.draft.get(skill.id, 0)}/{skill.max_rank}")
        if landscape:
            detail = pygame.Rect(graph.right+gap, y, w-graph.right-gap-pad, available)
        else:
            detail = pygame.Rect(pad, graph.bottom+gap, w-2*pad, bottom-graph.bottom-gap)
        pygame.draw.rect(surface, PANEL, detail, border_radius=7)
        self._details(surface, detail, preview, accent)
        fy = h-footer
        widths = (int((w-5*gap)/(3 if live else 4)),)*4
        x = gap
        for key, label, col in (("apply", "Übernehmen", accent), ("discard", "Verwerfen", EDGE),
                                ("reset", "Reset", EDGE), ("reduced", "FX: "+("reduziert" if self.reduced else "normal"), EDGE)):
            if live and key == "reduced":
                continue
            self._button(surface, key, (x, fy, widths[0], 38), label, col, key=="apply" and e.dirty)
            x += widths[0]+gap
        if e.confirm_reset:
            self.buttons = {}
            box = pygame.Rect(w//2-min(145,w//2-8), h//2-52, min(290,w-16), 104)
            pygame.draw.rect(surface, BG, box, border_radius=9)
            pygame.draw.rect(surface, accent, box, 2, border_radius=9)
            fee = e.service.reset_fee(e.spent(dict(e.profile.ranks)))
            unit = "Data Cores" if live else "Arena-Kerne"
            self._text(surface, f"Bestätigte Ränge zurücksetzen? ({fee} {unit})", (box.x+8, box.y+10), 14)
            self._button(surface, "reset_yes", (box.x+8, box.bottom-38, box.w//2-12, 30), "Bestätigen", accent)
            self._button(surface, "reset_no", (box.centerx+4, box.bottom-38, box.w//2-12, 30), "Abbrechen")
        return self.buttons

    def _details(self, surface, rect, preview, accent):
        e = self.editor
        skill = e.catalog.skills[e.selected]
        rank = e.draft.get(skill.id, 0)
        quote = e.quote(skill.id)
        pad = 7
        # Rank controls and scroll controls stay visible at every scroll position.
        bar = pygame.Rect(rect.x+pad, rect.bottom-43, rect.w-2*pad, 38)
        half = (bar.w-4)//2
        self._button(surface, "minus", (bar.x, bar.y, half, bar.h), "− Rang")
        self._button(surface, "plus", (bar.x+half+4, bar.y, half, bar.h), "+ Rang", accent, quote.allowed)
        scrollw = 25
        area = pygame.Rect(rect.x+pad, rect.y+5, rect.w-2*pad-scrollw-3, max(1, bar.y-rect.y-8))
        up = pygame.Rect(area.right+3, area.y, scrollw, min(32, area.h//2))
        down = pygame.Rect(area.right+3, area.bottom-min(32, area.h//2), scrollw, min(32, area.h//2))
        self._button(surface, "up", up, "")
        self._button(surface, "down", down, "")
        for button, direction in ((up, -1), (down, 1)):
            x, y = button.center
            pygame.draw.polygon(surface, MUTED, [(x-5, y-direction*3), (x+5, y-direction*3),
                                                  (x, y+direction*4)])
        lines = [(f"{skill.id} · {skill.name}  R{rank}/{skill.max_rank}", accent, 16)]
        lines.append((f"Nächster Rang {quote.rank} · {quote.cost} SP" if quote.cost else "Maximaler Rang erreicht", TEXT, 15))
        for label, have, need in e.requirements(skill.id):
            lines.append((f"{'OK' if have >= need else 'FEHLT'} · {label}: {have}/{need}",
                          (116, 225, 153) if have >= need else (255, 135, 125), 14))
        if quote.allowed:
            candidate = e.candidate(skill.id)
            for line in preview(e.draft, candidate, skill):
                lines.append((line, MUTED, 14))
        if quote.cost:
            lines.append((f"Regel für Rang {quote.rank} (r = {quote.rank})", ACCENTS[e.catalog.trees.index(e.tree)], 14))
        lines.append((skill.concept.get("Wirkung je Rang / Formel", ""), TEXT, 15))
        if e.message:
            lines.append((e.message, accent, 14))
        rendered = []
        for text, color, size in lines:
            for line in wrap(text, font(size), area.w):
                rendered.append((line, color, size))
        line_heights = [font(size).get_linesize()+1 for _, _, size in rendered]
        self.max_scroll = max(0, sum(line_heights)-area.h)
        e.scroll = min(e.scroll, self.max_scroll)
        old = surface.get_clip()
        surface.set_clip(area)
        y = area.y-e.scroll
        for (line, color, size), height in zip(rendered, line_heights):
            if y+height > area.y and y < area.bottom:
                self._text(surface, line, (area.x, y), size, color)
            y += height
        surface.set_clip(old)

    def action(self, key):
        e = self.editor
        if key.startswith("tree_"):
            e.select_tree(e.catalog.trees[int(key[5:])])
        elif key.startswith("node_"):
            e.select(key[5:])
        elif key == "plus":
            e.edit(e.selected, 1)
        elif key == "minus":
            e.edit(e.selected, -1)
        elif key == "discard":
            e.discard()
        elif key == "budget":
            options = e.BUDGETS
            for offset in range(1, len(options)+1):
                option = options[(options.index(e.budget)+offset) % len(options)]
                if option >= e.spent():
                    e.set_budget(option)
                    break
        elif key == "up":
            self.scroll(1)
        elif key == "down":
            self.scroll(-1)
        elif key == "reset":
            if e.profile.ranks:
                e.confirm_reset = True
        elif key == "reset_no":
            e.confirm_reset = False
        elif key == "reset_yes":
            from . import RuleViolation
            try:
                e.reset()
            except RuleViolation as exc:
                e.confirm_reset = False
                e.message = "Reset nicht möglich. Arena-Kerne prüfen."
                return None
            return "reset"
        elif key == "reduced":
            self.reduced = not self.reduced
            return "effects"
        elif key == "apply":
            return "apply" if e.apply() else None
        elif key == "back":
            return "back"
        return None
