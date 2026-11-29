import pygame
import math

_CACHE = {}


def cached(key, build):
    value = _CACHE.get(key)
    if value is None:
        value = build()
        _CACHE[key] = value
    return value


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def lighten(color, t):
    return mix(color[:3], (255, 255, 255), t)


def darken(color, t):
    return mix(color[:3], (0, 0, 0), t)


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def gradient(width, height, top, bottom):
    def build():
        surf = pygame.Surface((width, height)).convert()
        for y in range(height):
            pygame.draw.line(surf, mix(top, bottom, y / max(1, height - 1)), (0, y), (width, y))
        return surf
    return cached(("grad", width, height, top, bottom), build)


def glow_surface(radius, color, strength=1.0):
    def build():
        size = radius * 2
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        steps = max(8, radius // 3)
        for i in range(steps):
            r = int(radius * (1 - i / steps))
            a = int(255 * strength * (i / steps) ** 2 / 5)
            pygame.draw.circle(surf, (*color[:3], min(255, a + 2)), (radius, radius), r)
        return surf
    return cached(("glow", radius, tuple(color[:3]), strength), build)


def draw_glow(surface, pos, radius, color, strength=1.0):
    surf = glow_surface(int(radius), color, strength)
    surface.blit(surf, (int(pos[0] - radius), int(pos[1] - radius)))


def draw_star(surface, cx, cy, r, color, outline=None):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    pygame.draw.polygon(surface, color, pts)
    if outline:
        pygame.draw.polygon(surface, outline, pts, 2)


def text(surface, value, font, color, pos, center=False, shadow=False, midright=False):
    img = font.render(str(value), True, color)
    rect = img.get_rect()
    if center:
        rect.center = pos
    elif midright:
        rect.midright = pos
    else:
        rect.topleft = pos
    if shadow:
        sh = font.render(str(value), True, (6, 10, 20))
        sh.set_alpha(150)
        surface.blit(sh, rect.move(0, 2))
    surface.blit(img, rect)
    return rect


def title_text(surface, value, font, color, pos, outline=(8, 14, 28), thick=3):
    """Texto grande com contorno grosso, estilo logotipo de jogo."""
    base = font.render(str(value), True, outline)
    rect = base.get_rect(center=pos)
    for dx in range(-thick, thick + 1):
        for dy in range(-thick, thick + 1):
            if dx * dx + dy * dy <= thick * thick + 1:
                surface.blit(base, rect.move(dx, dy + 3))
    top = font.render(str(value), True, color)
    surface.blit(top, rect)
    return rect


def rounded(surface, rect, color, radius=14, border=None, width=2):
    if len(color) == 4 and color[3] < 255:
        panel(surface, rect, color, radius, border, width, shadow=False)
        return
    pygame.draw.rect(surface, color[:3], rect, border_radius=radius)
    if border:
        pygame.draw.rect(surface, border, rect, width, border_radius=radius)


def panel(surface, rect, fill=(13, 25, 43, 215), radius=18, border=None, width=2, shadow=True, sheen=True):
    """Painel translucido de verdade (alpha), com sombra suave e brilho superior."""
    rect = pygame.Rect(rect)
    key = ("panel", rect.w, rect.h, tuple(fill), radius, border, width, shadow, sheen)

    def build():
        pad = 16 if shadow else 0
        surf = pygame.Surface((rect.w + pad * 2, rect.h + pad * 2), pygame.SRCALPHA)
        if shadow:
            for i in range(7):
                grow = 7 - i
                a = 11
                pygame.draw.rect(surf, (0, 0, 0, a), (pad - grow, pad - grow + 6, rect.w + grow * 2, rect.h + grow * 2),
                                 border_radius=radius + grow)
        body = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
        pygame.draw.rect(body, fill, (0, 0, rect.w, rect.h), border_radius=radius)
        if sheen:
            top = pygame.Surface((rect.w, max(2, rect.h // 2)), pygame.SRCALPHA)
            for y in range(top.get_height()):
                a = int(26 * (1 - y / top.get_height()))
                pygame.draw.line(top, (255, 255, 255, a), (0, y), (rect.w, y))
            mask = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
            pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, rect.w, rect.h), border_radius=radius)
            tmp = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
            tmp.blit(top, (0, 0))
            tmp.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
            body.blit(tmp, (0, 0))
        if border:
            pygame.draw.rect(body, border, (0, 0, rect.w, rect.h), width, border_radius=radius)
        surf.blit(body, (pad, pad))
        return surf

    surf = cached(key, build)
    pad = 16 if shadow else 0
    surface.blit(surf, (rect.x - pad, rect.y - pad))


def wrap_lines(value, font, max_width):
    words = value.split()
    lines, current = [], ""
    for word in words:
        candidate = (current + " " + word).strip()
        if font.size(candidate)[0] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines

# ---------------------------------------------------------------- Obstaculos
def soft_shadow(surface, cx, y, w, h=14, alpha=95):
    def build():
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        for i in range(5):
            r = 1 - i * .14
            pygame.draw.ellipse(surf, (0, 0, 0, int(alpha / 5 + i * 3)), ((w - w * r) / 2, (h - h * r) / 2, w * r, h * r))
        return surf
    surface.blit(cached(("shadow", w, h, alpha), build), (cx - w // 2, y - h // 2))