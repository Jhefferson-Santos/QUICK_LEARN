import math

import pygame

from .drawing import cached, darken, lighten, mix, panel, text, wrap_lines
from .visual_config import CYAN, GOLD, INK, MUTED, WHITE

FONT_NAMES = "segoeui,segoeuivariable,seguiemj,opensans,arial,helvetica"


class GameFonts:
    def __init__(self):
        self.body = make_font(22)
        self.small = make_font(17)
        self.tiny = make_font(14)
        self.bold = make_font(25, True)
        self.question_compact = make_font(21, True)
        self.heading = make_font(32, True)
        self.button = make_font(22, True)
        self.title = make_font(52, True)
        self.huge = make_font(66, True)
        self.giant = make_font(92, True)
        self.code = pygame.font.SysFont("consolas,cascadiamono,dejavusansmono,couriernew", 18)


class Widgets:
    def __init__(self, *, small, tiny, bold, lang_style):
        self.small = small
        self.tiny = tiny
        self.bold = bold
        self.lang_style = lang_style

    def draw_lang_badge(self, surface, lang, center, size, selected=False):
        color, short, _, _ = self.lang_style[lang]
        rect = pygame.Rect(0, 0, size, size)
        rect.center = center
        pygame.draw.rect(surface, darken(color, .45), rect.move(0, 4), border_radius=size // 4)
        pygame.draw.rect(surface, color, rect, border_radius=size // 4)
        shine = pygame.Rect(rect.x + 4, rect.y + 4, rect.w - 8, rect.h // 2 - 4)
        sh = pygame.Surface(shine.size, pygame.SRCALPHA)
        pygame.draw.rect(sh, (255, 255, 255, 46), (0, 0, shine.w, shine.h), border_radius=size // 5)
        surface.blit(sh, shine)
        pygame.draw.rect(surface, lighten(color, .45), rect, 2, border_radius=size // 4)
        fnt = cached(("badgefont", size), lambda: make_font(max(14, int(size * .42)), True))
        text(surface, short, fnt, WHITE, rect.center, True, shadow=True)

    def keycap(self, surface, label, center, font=None, min_w=34, color=(232, 238, 246)):
        font = font or self.tiny
        img = font.render(label, True, (28, 38, 56))
        w = max(min_w, img.get_width() + 18)
        rect = pygame.Rect(0, 0, w, 28)
        rect.center = center
        pygame.draw.rect(surface, (90, 104, 128), rect.move(0, 3), border_radius=7)
        pygame.draw.rect(surface, color, rect, border_radius=7)
        pygame.draw.rect(surface, (255, 255, 255), rect.inflate(-6, -6), 1, border_radius=5)
        surface.blit(img, img.get_rect(center=rect.center))
        return rect

    def pill(self, surface, rect, label, color, font=None, text_color=WHITE):
        font = font or self.tiny
        rect = pygame.Rect(rect)
        pygame.draw.rect(surface, color, rect, border_radius=rect.h // 2)
        pygame.draw.rect(surface, lighten(color, .35), rect, 1, border_radius=rect.h // 2)
        text(surface, label, font, text_color, rect.center, True)

    def speech_bubble(self, surface, center, message, tail_to, font=None, max_w=300, color=(250, 252, 255), ink=INK, pop=1.0):
        font = font or self.small
        lines = wrap_lines(message, font, max_w)
        lw = max(font.size(l)[0] for l in lines)
        lh = font.get_linesize()
        w, h = lw + 36, lh * len(lines) + 24
        w, h = int(w * pop), int(h * pop)
        if w < 10:
            return
        rect = pygame.Rect(0, 0, w, h)
        rect.center = center
        tx, ty = tail_to
        base_x = max(rect.left + 22, min(rect.right - 22, tx))
        tail = [(base_x - 12, rect.bottom - 2), (base_x + 12, rect.bottom - 2), (tx, ty)]
        pygame.draw.polygon(surface, (10, 16, 28), [(p[0], p[1] + 3) for p in tail])
        pygame.draw.rect(surface, (10, 16, 28), rect.move(0, 4), border_radius=16)
        pygame.draw.rect(surface, color, rect, border_radius=16)
        pygame.draw.polygon(surface, color, tail)
        pygame.draw.rect(surface, ink, rect, 3, border_radius=16)
        pygame.draw.line(surface, ink, tail[0], tail[2], 3)
        pygame.draw.line(surface, ink, tail[1], tail[2], 3)
        pygame.draw.line(surface, color, (tail[0][0] + 3, tail[0][1]), (tail[1][0] - 3, tail[1][1]), 5)
        if pop >= 0.95:
            for i, line in enumerate(lines):
                text(surface, line, font, ink, (rect.centerx, rect.y + 12 + lh // 2 + i * lh), True)

    def button(self, surface, rect, label, accent=CYAN, selected=False, font=None, sub=None, hover=None, badge=None, number=None):
        """Botao grande com hover, destaque e faixa de cor."""
        rect = pygame.Rect(rect)
        hov = is_hover(rect) if hover is None else hover
        lift = -3 if hov else 0
        r = rect.move(0, lift)
        base = (31, 58, 84, 238)
        if selected:
            base = (*mix((31, 58, 84), accent, .45), 245)
        elif hov:
            base = (*mix((31, 58, 84), accent, .22), 245)
        panel(surface, r, base, 14, accent if (selected or hov) else mix(accent, (60, 80, 105), .55), 3 if (selected or hov) else 2, shadow=True)
        pygame.draw.rect(surface, accent, (r.x + 10, r.y + 10, 6, r.h - 20), border_radius=3)
        font = font or self.bold
        cx = r.centerx + (14 if badge or number else 6)
        if badge:
            self.draw_lang_badge(surface, badge, (r.x + 52, r.centery), min(r.h - 22, 48))
        if number is not None:
            pygame.draw.circle(surface, accent, (r.x + 42, r.centery), 17)
            text(surface, str(number), self.small, INK, (r.x + 42, r.centery), True)
        if sub:
            text(surface, label, font, WHITE, (cx, r.centery - 12), True, shadow=True)
            text(surface, sub, self.tiny, MUTED, (cx, r.centery + 16), True)
        else:
            text(surface, label, font, WHITE, (cx, r.centery), True, shadow=True)
        return r

    def back_button(self, surface, pos=(28, 26)):
        rect = pygame.Rect(pos[0], pos[1], 196, 46)
        hov = is_hover(rect)
        panel(surface, rect, (24, 38, 58, 235) if not hov else (44, 72, 100, 245), 23, MUTED if hov else (88, 108, 134), 2)
        draw_icon(surface, "back", (rect.x + 30, rect.centery), 26, WHITE)
        text(surface, "VOLTAR", self.small, WHITE, (rect.x + 56, rect.centery - 11))
        self.keycap(surface, "ESC", (rect.right - 34, rect.centery), self.tiny, 40)
        return rect

    def draw_name_tag(self, surface, center_x, y, label, color):
        w = self.tiny.size(label)[0] + 26
        self.pill(surface, (center_x - w // 2, y, w, 22), label, darken(color, .35), self.tiny)



def make_font(size, bold=False):
    return pygame.font.SysFont(FONT_NAMES, size, bold=bold)

def fit_font(value, max_width, start_size=52, min_size=24, bold=True):
    """Retorna uma fonte que mantém o texto dentro da largura informada."""
    for size in range(start_size, min_size - 1, -2):
        candidate = make_font(size, bold)
        if candidate.size(str(value))[0] <= max_width:
            return candidate
    return make_font(min_size, bold)


# ---------------------------------------------------------------- Cache e primitivas
def mouse_pos():
    try:
        return pygame.mouse.get_pos()
    except pygame.error:
        return (-1, -1)


def is_hover(rect):
    return pygame.Rect(rect).collidepoint(mouse_pos())


# ---------------------------------------------------------------- Icones vetoriais
def heart_points(cx, cy, size):
    pts = []
    for i in range(36):
        t = i / 36 * math.tau
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * size / 34, cy + y * size / 34 - size * 0.04))
    return pts


def draw_heart(surface, cx, cy, size, full=True, pulse=0.0):
    size = size * (1 + pulse)
    pts = heart_points(cx, cy, size)
    if full:
        pygame.draw.polygon(surface, (255, 84, 102), pts)
        pygame.draw.polygon(surface, (140, 24, 48), pts, 2)
        pygame.draw.circle(surface, (255, 190, 200), (int(cx - size * 0.2), int(cy - size * 0.18)), max(2, int(size * 0.09)))
    else:
        pygame.draw.polygon(surface, (38, 50, 72), pts)
        pygame.draw.polygon(surface, (84, 100, 126), pts, 2)


def draw_coin(surface, cx, cy, r):
    pygame.draw.circle(surface, (176, 112, 20), (cx, cy + 1), r)
    pygame.draw.circle(surface, GOLD, (cx, cy), r)
    pygame.draw.circle(surface, (255, 226, 130), (cx, cy), max(2, r - 4), 2)
    pygame.draw.line(surface, (190, 125, 25), (cx, cy - r // 2), (cx, cy + r // 2), 2)


def draw_icon(surface, kind, center, size, color):
    cx, cy = center
    s = size
    if kind == "quiz":
        pygame.draw.circle(surface, color, center, s // 2, 5)
        fnt = cached(("qfont", s), lambda: make_font(int(s * .8), True))
        text(surface, "?", fnt, color, (cx, cy + 1), True)
    elif kind == "book":
        left = [(cx - s * .5, cy - s * .3), (cx, cy - s * .18), (cx, cy + s * .38), (cx - s * .5, cy + s * .26)]
        right = [(cx + s * .5, cy - s * .3), (cx, cy - s * .18), (cx, cy + s * .38), (cx + s * .5, cy + s * .26)]
        pygame.draw.polygon(surface, color, left)
        pygame.draw.polygon(surface, lighten(color, .25), right)
        pygame.draw.polygon(surface, (14, 24, 40), left, 3)
        pygame.draw.polygon(surface, (14, 24, 40), right, 3)
        for i in range(3):
            yy = cy - s * .06 + i * s * .1
            pygame.draw.line(surface, (14, 24, 40), (cx - s * .38, yy - s * .02), (cx - s * .1, yy + s * .03), 2)
            pygame.draw.line(surface, (14, 24, 40), (cx + s * .1, yy + s * .03), (cx + s * .38, yy - s * .02), 2)
    elif kind == "back":
        pygame.draw.line(surface, color, (cx + s * .3, cy), (cx - s * .3, cy), 4)
        pygame.draw.line(surface, color, (cx - s * .3, cy), (cx - s * .05, cy - s * .25), 4)
        pygame.draw.line(surface, color, (cx - s * .3, cy), (cx - s * .05, cy + s * .25), 4)
    elif kind == "bulb":
        pygame.draw.circle(surface, color, (cx, int(cy - s * .1)), int(s * .3))
        pygame.draw.rect(surface, darken(color, .35), (cx - s * .14, cy + s * .2, s * .28, s * .16), border_radius=3)
    elif kind == "link":
        pygame.draw.rect(surface, color, (cx - s * .4, cy - s * .2, s * .5, s * .4), 3, border_radius=8)
        pygame.draw.rect(surface, color, (cx - s * .1, cy - s * .2, s * .5, s * .4), 3, border_radius=8)
    elif kind == "clock":
        pygame.draw.circle(surface, color, center, s // 2, 3)
        pygame.draw.line(surface, color, center, (cx, cy - s * .3), 3)
        pygame.draw.line(surface, color, center, (cx + s * .2, cy + s * .08), 3)
