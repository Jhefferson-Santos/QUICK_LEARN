import math
import random

import pygame

from .drawing import cached, darken, draw_glow, gradient, lighten, mix, soft_shadow
from .visual_config import GOLD, H, OUTLINE, W, WHITE

# ---------------------------------------------------------------- Cenarios em camadas (parallax)
SIDEWALK_Y = 410
CURB_Y = 452
ROAD_Y = 462
GROUND_Y = 585   # linha onde os personagens correm

SCENE_LOOK = {
    "Facil": {"sky": ((104, 188, 246), (224, 244, 252)), "night": False},
    "Medio": {"sky": ((92, 134, 182), (206, 220, 232)), "night": False},
    "Dificil": {"sky": ((8, 10, 32), (74, 44, 104)), "night": True},
}


def wrap_draw(fn, x, width):
    """Desenha um elemento que pode cruzar a emenda do tile (para loop perfeito)."""
    fn(x)
    if x + width > W:
        fn(x - W)


def blit_tile(surface, tile, offset, y):
    tw = tile.get_width()
    x = -(int(offset) % tw)
    while x < W:
        surface.blit(tile, (x, y))
        x += tw


def _rng(diff, salt):
    return random.Random(hash((diff, salt)) & 0xFFFF)


def _window_grid(surf, x, y, w, h, on, off, rng, lit_chance=.45, ww=9, wh=13, gx=22, gy=28):
    for wy in range(int(y + 14), int(y + h - 14), gy):
        for wx in range(int(x + 10), int(x + w - 10 - ww), gx):
            col = on if rng.random() < lit_chance else off
            pygame.draw.rect(surf, col, (wx, wy, ww, wh), border_radius=2)


def build_sky(diff):
    top, bottom = SCENE_LOOK[diff]["sky"]
    surf = gradient(W, 470, top, bottom).copy()
    if diff == "Facil":
        draw_glow(surf, (1010, 120), 190, (255, 240, 170), .9)
        pygame.draw.circle(surf, (255, 246, 190), (1010, 120), 52)
        pygame.draw.circle(surf, (255, 252, 225), (1010, 120), 40)
    elif diff == "Medio":
        draw_glow(surf, (880, 170), 220, (255, 232, 190), .6)
        pygame.draw.circle(surf, (255, 240, 214), (880, 170), 46)
    else:
        draw_glow(surf, (900, 176), 230, (150, 160, 255), .75)
        pygame.draw.circle(surf, (236, 240, 255), (900, 176), 48)
        for cx, cy, r in ((884, 162, 9), (916, 186, 7), (902, 198, 5), (920, 158, 4)):
            pygame.draw.circle(surf, (205, 210, 238), (cx, cy), r)
    return surf


def build_clouds(diff):
    surf = pygame.Surface((W, 220), pygame.SRCALPHA)
    rng = _rng(diff, "cloud")
    if diff == "Dificil":
        base, shade = (66, 54, 110, 150), (50, 40, 90, 150)
    elif diff == "Medio":
        base, shade = (246, 248, 252, 215), (214, 224, 238, 215)
    else:
        base, shade = (255, 255, 255, 245), (222, 238, 250, 245)

    def cloud(x, y, s):
        def one(ox):
            for dx, dy, r in ((0, 0, 24), (28, -12, 31), (60, -2, 25), (86, 6, 20), (-22, 8, 18)):
                pygame.draw.circle(surf, shade, (int(ox + dx * s), int(y + dy * s + 5 * s)), int(r * s))
            for dx, dy, r in ((0, 0, 24), (28, -12, 31), (60, -2, 25), (86, 6, 20), (-22, 8, 18)):
                pygame.draw.circle(surf, base, (int(ox + dx * s), int(y + dy * s)), int(r * s))
            pygame.draw.rect(surf, base, (int(ox - 22 * s), int(y), int(130 * s), int(24 * s)), border_radius=int(12 * s))
        wrap_draw(one, x, 160 * s)

    for i in range(5):
        cloud(60 + i * 270 + rng.randint(-40, 40), 40 + rng.randint(0, 100), rng.uniform(.7, 1.15))
    return surf


def build_far(diff):
    """Plano distante: colinas (bairro) ou arranha-ceus (centro / noite)."""
    surf = pygame.Surface((W, 230), pygame.SRCALPHA)
    rng = _rng(diff, "far")
    base_y = 230
    if diff == "Facil":
        for layer, (col, amp, phase, yoff) in enumerate(((  (154, 204, 196), 42, 0.0, 90), ((124, 186, 160), 34, 1.7, 55))):
            pts = [(0, base_y)]
            for x in range(0, W + 1, 8):
                y = base_y - yoff - amp * (0.5 + 0.5 * math.sin(x / W * math.tau * 2 + phase)) - 14 * math.sin(x / W * math.tau * 5 + phase)
                pts.append((x, y))
            pts.append((W, base_y))
            pygame.draw.polygon(surf, col, pts)
        for i in range(26):
            tx = rng.randint(0, W)
            ty = base_y - rng.randint(18, 70)
            pygame.draw.circle(surf, (96, 164, 128), (tx, ty), rng.randint(6, 11))
    else:
        night = diff == "Dificil"
        body = (46, 40, 92) if night else (126, 156, 186)
        light = (255, 214, 120) if night else (222, 232, 238)
        dim = (62, 56, 112) if night else (140, 168, 196)
        x = -20
        while x < W:
            bw = rng.randint(54, 112)
            bh = rng.randint(110, 215)

            def one(ox, bw=bw, bh=bh):
                pygame.draw.rect(surf, body, (ox, base_y - bh, bw, bh))
                pygame.draw.rect(surf, darken(body, .12), (ox + bw * .72, base_y - bh, bw * .28, bh))
                _window_grid(surf, ox, base_y - bh, bw, bh, light, dim, rng, .32 if not night else .5, 6, 9, 16, 22)
            wrap_draw(one, x, bw)
            if rng.random() < .35:
                ax = x + bw // 2
                pygame.draw.line(surf, body, (ax, base_y - bh), (ax, base_y - bh - 28), 3)
                if night:
                    pygame.draw.circle(surf, (255, 80, 80), (ax, base_y - bh - 28), 3)
            x += bw + rng.randint(-6, 8)
    return surf


def _house(surf, x, base, rng, palette):
    w, h = rng.randint(120, 160), rng.randint(70, 95)
    body = rng.choice(palette)
    roof = rng.choice([(168, 78, 64), (92, 98, 140), (118, 88, 70), (80, 120, 110)])

    def one(ox):
        pygame.draw.rect(surf, OUTLINE, (ox - 2, base - h - 2, w + 4, h + 2), border_radius=3)
        pygame.draw.rect(surf, body, (ox, base - h, w, h))
        pygame.draw.rect(surf, darken(body, .1), (ox + w * .78, base - h, w * .22, h))
        pts = [(ox - 12, base - h), (ox + w / 2, base - h - 52), (ox + w + 12, base - h)]
        pygame.draw.polygon(surf, roof, pts)
        pygame.draw.polygon(surf, OUTLINE, pts, 3)
        pygame.draw.rect(surf, darken(roof, .25), (ox + w * .72, base - h - 46, 16, 30))
        for wx in (ox + 14, ox + w - 44):
            pygame.draw.rect(surf, (250, 250, 246), (wx - 3, base - h + 16, 36, 34), border_radius=3)
            pygame.draw.rect(surf, (150, 205, 232), (wx, base - h + 19, 30, 28), border_radius=2)
            pygame.draw.line(surf, (250, 250, 246), (wx + 15, base - h + 19), (wx + 15, base - h + 47), 2)
        pygame.draw.rect(surf, (116, 74, 54), (ox + w / 2 - 14, base - 46, 28, 46), border_top_left_radius=12, border_top_right_radius=12)
        pygame.draw.circle(surf, GOLD, (int(ox + w / 2 + 8), int(base - 22)), 2)
    wrap_draw(one, x, w + 20)
    return w


def _tree(surf, x, base, s=1.0, colors=((74, 158, 96), (92, 184, 110))):
    def one(ox):
        pygame.draw.rect(surf, (104, 72, 52), (ox - 5 * s, base - 46 * s, 10 * s, 46 * s))
        for dx, dy, r, c in ((0, -76, 30, colors[0]), (-20, -58, 22, colors[0]), (20, -58, 22, colors[0]), (-6, -84, 22, colors[1]), (10, -70, 17, colors[1])):
            pygame.draw.circle(surf, OUTLINE, (int(ox + dx * s), int(base + dy * s)), int(r * s + 2))
        for dx, dy, r, c in ((0, -76, 30, colors[0]), (-20, -58, 22, colors[0]), (20, -58, 22, colors[0]), (-6, -84, 22, colors[1]), (10, -70, 17, colors[1])):
            pygame.draw.circle(surf, c, (int(ox + dx * s), int(base + dy * s)), int(r * s))
    wrap_draw(one, x - 40 * s, 80 * s)


def build_mid(diff):
    surf = pygame.Surface((W, 260), pygame.SRCALPHA)
    rng = _rng(diff, "mid")
    base = 260
    if diff == "Facil":
        pastel = [(246, 214, 160), (190, 224, 200), (240, 190, 190), (200, 210, 244), (252, 238, 180), (178, 222, 232)]
        x = 10
        while x < W - 150:
            w = _house(surf, x, base, rng, pastel)
            x += w + rng.randint(26, 70)
            if rng.random() < .8:
                _tree(surf, x - 14, base, rng.uniform(.7, 1.0))
                x += 36
        # cerca baixa
        for fx in range(0, W, 14):
            pygame.draw.rect(surf, (244, 242, 236), (fx, base - 20, 8, 20))
        pygame.draw.rect(surf, (244, 242, 236), (0, base - 15, W, 4))
    else:
        night = diff == "Dificil"
        palettes = [(86, 98, 124), (112, 124, 148), (140, 118, 104), (98, 120, 132), (150, 142, 128)] if not night else \
                   [(28, 30, 62), (36, 30, 70), (26, 38, 70), (42, 34, 66)]
        on = (255, 222, 140) if not night else (255, 205, 96)
        off = (170, 190, 208) if not night else (44, 50, 92)
        neon = [(255, 82, 170), (60, 226, 255), (170, 110, 255), (120, 255, 170)]
        awn = [(224, 84, 74), (80, 160, 200), (236, 176, 60), (90, 180, 120)]
        x = 0
        while x < W:
            bw = rng.randint(96, 170)
            bh = rng.randint(120, 245)
            col = rng.choice(palettes)

            def one(ox, bw=bw, bh=bh, col=col):
                pygame.draw.rect(surf, OUTLINE, (ox - 2, base - bh - 2, bw + 4, bh + 2))
                pygame.draw.rect(surf, col, (ox, base - bh, bw, bh))
                pygame.draw.rect(surf, darken(col, .2), (ox + bw * .8, base - bh, bw * .2, bh))
                pygame.draw.rect(surf, lighten(col, .15), (ox - 3, base - bh - 6, bw + 6, 8))
                _window_grid(surf, ox, base - bh, bw, bh - 44, on, off, rng, .5 if night else .4, 12, 17, 28, 34)
                # fachada de loja
                pygame.draw.rect(surf, (22, 26, 40) if night else (60, 70, 88), (ox + 6, base - 38, bw - 12, 38))
                pygame.draw.rect(surf, on if night else (186, 214, 230), (ox + 12, base - 32, bw - 24, 26), border_radius=3)
                pygame.draw.rect(surf, (rng.choice(neon) if night else rng.choice(awn)), (ox + 2, base - 46, bw - 4, 12), border_radius=3)
            wrap_draw(one, x, bw)
            if night and rng.random() < .6:
                nx = x + rng.randint(8, max(9, bw - 50))
                ny = base - bh + rng.randint(20, max(21, bh - 100))
                ncol = rng.choice(neon)

                def sign(ox, nx=nx, ny=ny, ncol=ncol):
                    draw_glow(surf, (ox - x + nx + 20, ny + 10), 50, ncol, .9)
                    pygame.draw.rect(surf, ncol, (ox - x + nx, ny, 40, 18), 3, border_radius=5)
                wrap_draw(lambda ox, s=sign: s(ox), x, bw)
            x += bw + rng.randint(2, 10)
    return surf


def build_sidewalk(diff):
    surf = pygame.Surface((W, CURB_Y - SIDEWALK_Y), pygame.SRCALPHA)
    night = diff == "Dificil"
    top = (170, 168, 164) if not night else (62, 62, 86)
    bot = (146, 144, 142) if not night else (46, 46, 68)
    surf.blit(gradient(W, surf.get_height(), top, bot), (0, 0))
    if diff == "Facil":
        pygame.draw.rect(surf, (96, 170, 96), (0, 0, W, 7))
        for gx in range(0, W, 9):
            pygame.draw.line(surf, (126, 196, 110), (gx, 7), (gx + 2, 2), 2)
    for jx in range(0, W, 80):
        pygame.draw.line(surf, darken(bot, .2), (jx, 8), (jx - 10, surf.get_height()), 2)
    pygame.draw.line(surf, lighten(top, .25), (0, 8 if diff == "Facil" else 1), (W, 8 if diff == "Facil" else 1), 2)
    return surf


def build_curb(diff):
    surf = pygame.Surface((W, ROAD_Y - CURB_Y), pygame.SRCALPHA)
    night = diff == "Dificil"
    pygame.draw.rect(surf, (206, 204, 200) if not night else (88, 88, 116), (0, 0, W, 6))
    pygame.draw.rect(surf, (120, 120, 126) if not night else (48, 48, 70), (0, 6, W, 4))
    return surf


def build_props(diff):
    """Elementos na calcada (arvores, postes, semaforos). Tile com 150 de altura + poca de luz."""
    height = 230
    surf = pygame.Surface((W, height), pygame.SRCALPHA)
    rng = _rng(diff, "props")
    base = 150   # coincide com y=440 na tela quando o tile esta em y=290
    if diff == "Facil":
        for tx in (150, 580, 980):
            _tree(surf, tx, base, 1.05)
        for bx in (330, 780, 1170):
            pygame.draw.ellipse(surf, OUTLINE, (bx - 26, base - 26, 52, 32))
            pygame.draw.ellipse(surf, (84, 170, 92), (bx - 24, base - 24, 48, 28))
            pygame.draw.circle(surf, (250, 130, 160), (bx - 9, base - 15), 4)
            pygame.draw.circle(surf, (252, 220, 90), (bx + 8, base - 12), 4)
        for hx in (420, 1060):  # caixa de correio / hidrante
            pygame.draw.rect(surf, OUTLINE, (hx - 9, base - 34, 18, 36), border_radius=4)
            pygame.draw.rect(surf, (210, 70, 64), (hx - 7, base - 32, 14, 32), border_radius=3)
    else:
        night = diff == "Dificil"
        for lx in (60, 380, 700, 1020):
            pygame.draw.rect(surf, OUTLINE, (lx - 5, base - 128, 10, 130))
            pygame.draw.rect(surf, (96, 104, 122) if not night else (60, 62, 96), (lx - 3, base - 126, 6, 126))
            pygame.draw.rect(surf, (96, 104, 122) if not night else (60, 62, 96), (lx - 3, base - 128, 42, 6), border_radius=3)
            pygame.draw.rect(surf, OUTLINE, (lx + 26, base - 126, 20, 9), border_radius=4)
            if night:
                draw_glow(surf, (lx + 36, base - 118), 120, (255, 214, 140), .95)
                pygame.draw.rect(surf, (255, 240, 190), (lx + 28, base - 125, 16, 6), border_radius=3)
                # poca de luz no asfalto
                pool = pygame.Surface((260, 60), pygame.SRCALPHA)
                for i in range(10):
                    r = 1 - i / 10
                    pygame.draw.ellipse(pool, (255, 214, 140, 7 + i * 3), (130 - 130 * r, 30 - 30 * r, 260 * r, 60 * r))
                surf.blit(pool, (lx + 36 - 130, base + 52))
            else:
                pygame.draw.rect(surf, (255, 246, 206), (lx + 28, base - 125, 16, 5), border_radius=2)
        for tx in (230, 870):  # semaforo / ponto de onibus
            pygame.draw.rect(surf, OUTLINE, (tx - 4, base - 96, 8, 98))
            pygame.draw.rect(surf, (70, 76, 90), (tx - 2, base - 94, 4, 94))
            pygame.draw.rect(surf, OUTLINE, (tx - 12, base - 124, 24, 50), border_radius=6)
            pygame.draw.rect(surf, (38, 42, 54), (tx - 10, base - 122, 20, 46), border_radius=5)
            for i, col in enumerate(((236, 70, 66), (250, 200, 60), (70, 210, 120))):
                lit = (i == (2 if tx == 230 else 0))
                c = col if lit else darken(col, .72)
                pygame.draw.circle(surf, c, (tx, base - 112 + i * 15), 5)
                if lit and night:
                    draw_glow(surf, (tx, base - 112 + i * 15), 34, col, .9)
        for bx in (520, 1180):  # lixeira / banca
            pygame.draw.rect(surf, OUTLINE, (bx - 14, base - 34, 28, 36), border_radius=4)
            pygame.draw.rect(surf, (74, 140, 120) if not night else (40, 80, 90), (bx - 12, base - 32, 24, 32), border_radius=3)
    return surf


def build_road(diff):
    h = H - ROAD_Y
    surf = pygame.Surface((W, h)).convert()
    night = diff == "Dificil"
    top, bot = {"Facil": ((92, 98, 110), (58, 64, 76)), "Medio": ((78, 84, 98), (46, 52, 66)),
                "Dificil": ((44, 44, 72), (22, 24, 40))}[diff]
    surf.blit(gradient(W, h, top, bot), (0, 0))
    rng = _rng(diff, "road")
    for _ in range(260):
        px, py = rng.randint(0, W), rng.randint(6, h - 4)
        c = mix(top, bot, py / h)
        c = lighten(c, .08) if rng.random() < .5 else darken(c, .18)
        surf.set_at((px, py), c)
        surf.set_at((min(W - 1, px + 1), py), c)
    # faixa de pedestre/linha da via
    pygame.draw.rect(surf, (236, 226, 170) if not night else (206, 190, 130), (0, 5, W, 4))
    for dx in range(0, W, 160):
        pygame.draw.rect(surf, (240, 230, 190) if not night else (210, 200, 160), (dx + 20, 174, 90, 9), border_radius=3)
        pygame.draw.rect(surf, darken(top, .2), (dx + 20, 183, 90, 3))
    for rx in (240, 940):
        pygame.draw.ellipse(surf, darken(top, .3), (rx, 100, 46, 14))
    if night:
        for rx, col in ((200, (255, 90, 170)), (560, (70, 230, 255)), (860, (170, 120, 255)), (1100, (255, 210, 120))):
            streak = pygame.Surface((22, 160), pygame.SRCALPHA)
            for yy in range(160):
                pygame.draw.line(streak, (*col, int(38 * (1 - yy / 160))), (0, yy), (22, yy))
            surf.blit(streak, (rx, 0))
    return surf


def build_vignette(night):
    def build():
        surf = pygame.Surface((W, H), pygame.SRCALPHA)
        steps = 26
        for i in range(steps):
            a = int((34 if not night else 70) * (1 - i / steps) ** 2)
            inset = i * 7
            pygame.draw.rect(surf, (0, 0, 0, a), (inset, inset, W - inset * 2, H - inset * 2), 9, border_radius=60)
        return surf
    return cached(("vignette", night), build)


def get_scene(diff):
    def build():
        return {
            "sky": build_sky(diff), "clouds": build_clouds(diff), "far": build_far(diff), "mid": build_mid(diff),
            "sidewalk": build_sidewalk(diff), "curb": build_curb(diff), "props": build_props(diff), "road": build_road(diff),
        }
    return cached(("scene", diff), build)


def draw_background_car(surface, x, y, color, s, night):
    draw_car(surface, x, y, color, s, 0, night, ambient=True)


def draw_bg(surface, difficulty, scroll, tick, speed_lines=False):
    sc = get_scene(difficulty)
    night = SCENE_LOOK[difficulty]["night"]
    surface.blit(sc["sky"], (0, 0))
    if night:
        for i in range(70):
            sx = (i * 173) % W
            sy = (i * 61) % 300
            tw = 0.5 + 0.5 * math.sin(tick * 0.04 + i * 1.7)
            col = mix((70, 76, 130), (240, 244, 255), tw)
            pygame.draw.circle(surface, col, (sx, sy), 1 + (i % 3 == 0))
    blit_tile(surface, sc["clouds"], scroll * 0.05 + tick * 0.12, 30)
    blit_tile(surface, sc["far"], scroll * 0.16, 180)
    blit_tile(surface, sc["mid"], scroll * 0.40, 150)
    # estrada primeiro (props projetam luz sobre ela)
    blit_tile(surface, sc["road"], scroll, ROAD_Y)
    # transito ao fundo (somente centro e cidade noturna)
    if difficulty in ("Medio", "Dificil"):
        colors = [(214, 84, 76), (70, 130, 200), (236, 190, 70), (110, 190, 130), (180, 180, 190)]
        for i in range(4):
            cx = (i * 420 + 100 - scroll * 1.5 - tick * 0.4) % (W + 360) - 200
            draw_background_car(surface, cx, ROAD_Y + 34 + (i % 2) * 10, colors[(i * 2) % len(colors)], .5, night)
    blit_tile(surface, sc["sidewalk"], scroll * 0.85, SIDEWALK_Y)
    blit_tile(surface, sc["curb"], 0, CURB_Y)
    blit_tile(surface, sc["props"], scroll * 0.85, 290)
    if speed_lines:
        for i in range(14):
            ly = 470 + (i * 53) % 230
            lx = (-(tick * (14 + i % 5 * 4)) + i * 211) % (W + 200) - 100
            length = 60 + (i % 4) * 30
            pygame.draw.line(surface, (132, 140, 156) if not night else (70, 76, 128), (lx, ly), (lx + length, ly), 2)
    # gradiente escurecendo a base (area do HUD inferior)
    shade = cached(("bottom_shade",), lambda: _bottom_shade())
    surface.blit(shade, (0, H - 70))
    surface.blit(build_vignette(night), (0, 0))


def _bottom_shade():
    surf = pygame.Surface((W, 70), pygame.SRCALPHA)
    for y in range(70):
        pygame.draw.line(surf, (6, 10, 22, int(170 * (y / 70) ** 1.4)), (0, y), (W, y))
    return surf


def draw_car(surface, x, y, color, s=1.0, tick=0, night=False, ambient=False):
    """Carro virado para a esquerda (vem em direcao ao policial)."""
    bob = math.sin(tick * .3) * 1.2 * s if not ambient else 0
    x, y = int(x), int(y + bob)
    soft_shadow(surface, int(x + 60 * s), int(y + 2), int(140 * s), int(16 * s))
    dark = darken(color, .35)
    light = lighten(color, .3)
    cabin = [(x + 34 * s, y - 46 * s), (x + 50 * s, y - 74 * s), (x + 92 * s, y - 74 * s), (x + 108 * s, y - 46 * s)]
    pygame.draw.polygon(surface, OUTLINE, [(px, py) for px, py in cabin], 0)
    pygame.draw.polygon(surface, color, [(px, py + 1) for px, py in cabin])
    pygame.draw.polygon(surface, OUTLINE, cabin, max(2, int(3 * s)))
    win = (150, 208, 232) if not night else (96, 140, 190)
    pygame.draw.polygon(surface, win, [(x + 42 * s, y - 49 * s), (x + 54 * s, y - 70 * s), (x + 68 * s, y - 70 * s), (x + 68 * s, y - 49 * s)])
    pygame.draw.polygon(surface, win, [(x + 73 * s, y - 49 * s), (x + 73 * s, y - 70 * s), (x + 90 * s, y - 70 * s), (x + 102 * s, y - 49 * s)])
    pygame.draw.line(surface, (255, 255, 255), (x + 46 * s, y - 52 * s), (x + 56 * s, y - 67 * s), max(1, int(2 * s)))
    body = pygame.Rect(x, int(y - 50 * s), int(124 * s), int(38 * s))
    pygame.draw.rect(surface, OUTLINE, body.inflate(4, 4), border_radius=int(14 * s))
    pygame.draw.rect(surface, color, body, border_radius=int(13 * s))
    pygame.draw.rect(surface, light, (body.x + 10 * s, body.y + 3 * s, body.w - 22 * s, max(2, 5 * s)), border_radius=3)
    pygame.draw.rect(surface, dark, (body.x + 6 * s, body.bottom - 9 * s, body.w - 12 * s, 7 * s), border_radius=3)
    pygame.draw.line(surface, dark, (x + 70 * s, y - 46 * s), (x + 70 * s, y - 20 * s), max(1, int(2 * s)))
    # faróis (esquerda) e lanterna (direita)
    pygame.draw.rect(surface, (255, 238, 160), (x + 1 * s, y - 40 * s, 10 * s, 9 * s), border_radius=3)
    pygame.draw.rect(surface, (230, 60, 56), (x + 114 * s, y - 40 * s, 8 * s, 9 * s), border_radius=3)
    if night and not ambient:
        beam = pygame.Surface((int(120 * s), int(60 * s)), pygame.SRCALPHA)
        pygame.draw.polygon(beam, (255, 240, 170, 60), [(int(120 * s), int(26 * s)), (0, 0), (0, int(60 * s))])
        surface.blit(beam, (x - 112 * s, y - 62 * s))
    for wx in (x + 28 * s, x + 96 * s):
        pygame.draw.circle(surface, OUTLINE, (int(wx), int(y - 7 * s)), int(15 * s))
        pygame.draw.circle(surface, (46, 48, 58), (int(wx), int(y - 7 * s)), int(12 * s))
        pygame.draw.circle(surface, (186, 192, 204), (int(wx), int(y - 7 * s)), int(6 * s))
        a = tick * (.4 if not ambient else .2)
        pygame.draw.line(surface, (110, 116, 130), (wx, y - 7 * s), (wx + math.cos(a) * 5 * s, y - 7 * s + math.sin(a) * 5 * s), 2)


def draw_obstacle(surface, kind, x, ground_y, frame=0, scale=1.0):
    s = scale
    x, y = int(x), int(ground_y)
    if kind == "BURACO":
        pygame.draw.ellipse(surface, (34, 36, 46), (x - 4 * s, y - 24 * s, 98 * s, 32 * s))
        pygame.draw.ellipse(surface, (16, 18, 26), (x + 4 * s, y - 20 * s, 82 * s, 24 * s))
        pygame.draw.ellipse(surface, (8, 10, 16), (x + 12 * s, y - 16 * s, 66 * s, 16 * s))
        pygame.draw.arc(surface, (150, 156, 168), (x + 2 * s, y - 22 * s, 86 * s, 26 * s), 0.25, 2.9, 3)
        for ang in (0.3, 1.2, 2.1, 2.9, 3.8, 5.0):
            cx, cy = x + 45 * s, y - 8 * s
            pygame.draw.line(surface, (26, 28, 36), (cx + math.cos(ang) * 40 * s, cy + math.sin(ang) * 11 * s),
                             (cx + math.cos(ang) * 56 * s, cy + math.sin(ang) * 15 * s), 2)
        for px, py in ((x - 2, y - 2), (x + 96 * s, y - 6), (x + 20 * s, y + 5)):
            pygame.draw.circle(surface, (96, 98, 108), (int(px), int(py)), 3)
    elif kind == "MURO":
        soft_shadow(surface, x + 38, y + 2, 94)
        rect = pygame.Rect(x, int(y - 80 * s), int(76 * s), int(80 * s))
        pygame.draw.rect(surface, OUTLINE, rect.inflate(6, 6), border_radius=6)
        pygame.draw.rect(surface, (186, 98, 82), rect, border_radius=4)
        pygame.draw.rect(surface, (160, 80, 68), (rect.right - 14 * s, rect.y, 14 * s, rect.h))
        for row in range(5):
            yy = rect.y + 16 * s * (row + 1)
            pygame.draw.line(surface, (232, 200, 178), (rect.x, yy), (rect.right, yy), 3)
            off = 0 if row % 2 else 19 * s
            for bx in range(int(rect.x + off + 19 * s), int(rect.right), int(38 * s)):
                pygame.draw.line(surface, (232, 200, 178), (bx, yy - 16 * s), (bx, yy), 3)
        pygame.draw.rect(surface, OUTLINE, (rect.x - 6, rect.y - 8, rect.w + 12, 12), border_radius=4)
        pygame.draw.rect(surface, (214, 210, 204), (rect.x - 4, rect.y - 6, rect.w + 8, 9), border_radius=3)
        pygame.draw.rect(surface, WHITE, (rect.x + 10, rect.y + 24, 24, 8), border_radius=3)
    elif kind == "CARRO":
        draw_car(surface, x, y, (214, 76, 68), s, frame)
    elif kind == "CACHORRO":
        phase = frame * .5
        soft_shadow(surface, x + 46, y + 2, 82, 12)
        dark, fur, belly = (102, 62, 38), (166, 112, 66), (226, 190, 150)
        pygame.draw.line(surface, OUTLINE, (x + 80 * s, y - 38 * s), (x + 94 * s, y - 56 * s + math.sin(frame * .7) * 7), int(10 * s))
        pygame.draw.line(surface, fur, (x + 80 * s, y - 38 * s), (x + 94 * s, y - 56 * s + math.sin(frame * .7) * 7), int(6 * s))
        for lx, off in ((24, 0), (36, math.pi), (62, math.pi), (74, 0)):
            sw = math.sin(phase + off) * 11 * s
            pygame.draw.line(surface, OUTLINE, (x + lx * s, y - 22 * s), (x + lx * s + sw, y - 3 * s), int(11 * s))
            pygame.draw.line(surface, dark if lx in (36, 62) else fur, (x + lx * s, y - 22 * s), (x + lx * s + sw, y - 3 * s), int(7 * s))
            pygame.draw.circle(surface, (240, 232, 220), (int(x + lx * s + sw), int(y - 3 * s)), int(5 * s))
        body = pygame.Rect(int(x + 16 * s), int(y - 52 * s), int(68 * s), int(34 * s))
        pygame.draw.ellipse(surface, OUTLINE, body.inflate(5, 5))
        pygame.draw.ellipse(surface, fur, body)
        pygame.draw.ellipse(surface, belly, (body.x + 12 * s, body.y + 18 * s, 44 * s, 14 * s))
        hx, hy = x + 16 * s, y - 48 * s
        pygame.draw.circle(surface, OUTLINE, (int(hx), int(hy)), int(17 * s + 2))
        pygame.draw.circle(surface, fur, (int(hx), int(hy)), int(17 * s))
        pygame.draw.polygon(surface, OUTLINE, [(hx + 2 * s, hy - 12 * s), (hx + 12 * s, hy - 34 * s), (hx + 24 * s, hy - 10 * s)])
        pygame.draw.polygon(surface, dark, [(hx + 5 * s, hy - 12 * s), (hx + 12 * s, hy - 29 * s), (hx + 21 * s, hy - 11 * s)])
        pygame.draw.ellipse(surface, OUTLINE, (hx - 24 * s, hy - 4 * s, 28 * s, 18 * s))
        pygame.draw.ellipse(surface, belly, (hx - 22 * s, hy - 2 * s, 24 * s, 14 * s))
        pygame.draw.circle(surface, (20, 20, 26), (int(hx - 21 * s), int(hy + 2 * s)), int(4 * s))
        pygame.draw.circle(surface, WHITE, (int(hx + 6 * s), int(hy - 7 * s)), int(5 * s))
        pygame.draw.circle(surface, (20, 20, 26), (int(hx + 4 * s), int(hy - 7 * s)), int(3 * s))
        pygame.draw.line(surface, (20, 20, 26), (int(hx - 2 * s), int(hy - 14 * s)), (int(hx + 9 * s), int(hy - 11 * s)), 3)
        pygame.draw.ellipse(surface, (240, 110, 130), (hx - 12 * s, hy + 8 * s, 8 * s, 10 * s + math.sin(frame * .7) * 2))
        pygame.draw.rect(surface, (220, 60, 66), (hx + 6 * s, hy + 10 * s, 12 * s, 6 * s), border_radius=3)
    elif kind == "CONE":
        soft_shadow(surface, x + 28, y + 2, 66, 12)
        pygame.draw.rect(surface, OUTLINE, (x - 4, y - 8 * s, 64 * s, 11 * s), border_radius=4)
        pygame.draw.rect(surface, (50, 52, 62), (x - 2, y - 6 * s, 60 * s, 8 * s), border_radius=3)
        cone = [(x + 28 * s, y - 70 * s), (x + 6 * s, y - 6 * s), (x + 50 * s, y - 6 * s)]
        pygame.draw.polygon(surface, OUTLINE, [(x + 28 * s, y - 75 * s), (x + 1 * s, y - 4 * s), (x + 55 * s, y - 4 * s)])
        pygame.draw.polygon(surface, (250, 124, 40), cone)
        pygame.draw.polygon(surface, (255, 164, 80), [(x + 28 * s, y - 70 * s), (x + 17 * s, y - 28 * s), (x + 28 * s, y - 28 * s)])
        pygame.draw.polygon(surface, WHITE, [(x + 22 * s, y - 52 * s), (x + 34 * s, y - 52 * s), (x + 38 * s, y - 38 * s), (x + 18 * s, y - 38 * s)])
        pygame.draw.polygon(surface, WHITE, [(x + 15 * s, y - 28 * s), (x + 41 * s, y - 28 * s), (x + 44 * s, y - 17 * s), (x + 12 * s, y - 17 * s)])
    elif kind == "LIXEIRA":
        soft_shadow(surface, x + 29, y + 2, 70, 12)
        body = [(x + 4 * s, y - 56 * s), (x + 54 * s, y - 56 * s), (x + 48 * s, y), (x + 10 * s, y)]
        pygame.draw.polygon(surface, OUTLINE, [(px + (-3 if px < x + 30 else 3), py) for px, py in body])
        pygame.draw.polygon(surface, (72, 150, 124), body)
        pygame.draw.polygon(surface, (50, 118, 98), [(x + 40 * s, y - 56 * s), (x + 54 * s, y - 56 * s), (x + 48 * s, y), (x + 36 * s, y)])
        for gx in (18, 29, 40):
            pygame.draw.line(surface, (40, 104, 86), (x + gx * s, y - 50 * s), (x + (gx - 2) * s, y - 6 * s), 3)
        pygame.draw.rect(surface, OUTLINE, (x - 2, y - 68 * s, 62 * s, 14 * s), border_radius=6)
        pygame.draw.rect(surface, (96, 184, 154), (x, y - 66 * s, 58 * s, 10 * s), border_radius=5)
        pygame.draw.rect(surface, OUTLINE, (x + 22 * s, y - 76 * s, 14 * s, 9 * s), border_radius=3)
        pygame.draw.circle(surface, WHITE, (int(x + 28 * s), int(y - 30 * s)), int(9 * s), 3)
    elif kind == "BARREIRA":
        soft_shadow(surface, x + 40, y + 2, 96, 12)
        for lx in (x + 8 * s, x + 66 * s):
            pygame.draw.rect(surface, OUTLINE, (lx - 3, y - 50 * s, 14 * s, 52 * s), border_radius=3)
            pygame.draw.rect(surface, (230, 230, 236), (lx, y - 48 * s, 8 * s, 48 * s))
        for i, yy in enumerate((y - 62 * s, y - 40 * s)):
            bar = pygame.Rect(x, int(yy), int(84 * s), int(17 * s))
            pygame.draw.rect(surface, OUTLINE, bar.inflate(4, 4), border_radius=4)
            pygame.draw.rect(surface, WHITE, bar, border_radius=3)
            for sx in range(bar.x + 4, bar.right - 8, 22):
                pygame.draw.polygon(surface, (230, 70, 62), [(sx, bar.bottom), (sx + 10, bar.y), (sx + 20, bar.y), (sx + 10, bar.bottom)])
        on = (frame // 14) % 2 == 0
        pygame.draw.circle(surface, OUTLINE, (int(x + 42 * s), int(y - 72 * s)), int(9 * s))
        pygame.draw.circle(surface, (255, 190, 60) if on else (120, 86, 40), (int(x + 42 * s), int(y - 72 * s)), int(6 * s))
        if on:
            draw_glow(surface, (x + 42 * s, y - 72 * s), 38, (255, 190, 60), 1.0)
    else:
        pygame.draw.rect(surface, (125, 125, 135), (x, y - 60 * s, 58 * s, 60 * s), border_radius=6)


def level_thumb(diff, size=(276, 150)):
    def build():
        full = pygame.Surface((W, H)).convert()
        draw_bg(full, diff, 0, 0)
        small = pygame.transform.smoothscale(full, size)
        mask = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, *size), border_radius=12)
        out = pygame.Surface(size, pygame.SRCALPHA)
        out.blit(small, (0, 0))
        out.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        return out
    return cached(("thumb", diff, size), build)


# Paleta de mapas da versão anterior dos cenários.
MAPS = {
    "Facil": {"sky": (139, 205, 239), "far": (111, 164, 157), "ground": (75, 151, 93), "road": (62, 67, 78), "name": "BAIRRO"},
    "Medio": {"sky": (105, 143, 180), "far": (73, 99, 126), "ground": (68, 111, 83), "road": (49, 55, 68), "name": "CENTRO URBANO"},
    "Dificil": {"sky": (17, 25, 55), "far": (34, 44, 78), "ground": (39, 80, 67), "road": (30, 34, 48), "name": "CIDADE NOTURNA"},
}
