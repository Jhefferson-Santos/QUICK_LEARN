import math

import pygame

from .drawing import soft_shadow
from .visual_config import GOLD, OUTLINE, WHITE


class CharacterRenderer:
    def __init__(self, sprites, run_cycles):
        self.sprites = sprites
        self.run_cycles = run_cycles
        self._scaled_sprites = {}
        self._avatars = {}


    def get_sprite_image(self, key, target_h):
        sprite = self.sprites.get(key)
        if sprite is None:
            return None
        k = (key, target_h)
        img = self._scaled_sprites.get(k)
        if img is None:
            ratio = sprite.get_width() / max(1, sprite.get_height())
            img = pygame.transform.smoothscale(sprite, (max(1, int(target_h * ratio)), max(1, target_h)))
            self._scaled_sprites[k] = img
        return img

    def draw_person(self, surface, x, ground_y, kind="police", frame=0, jump=0, scale=1.0, special=False,
                angle=0.0, dx=0, dy=0, flash=0.0, squash=1.0, vy=0.0, running=True, alpha=255, anchor_shadow=True):
        """Desenha personagens ilustrados com animacao procedural de corrida.
        A corrida combina: salto vertical a cada passada, inclinacao do tronco,
        compressao/alongamento (squash & stretch) e sombra que reage a altura.
        """
        sprite_key = "police" if kind == "police" else "thief"
        if kind == "police_victory":
            sprite_key = "police_victory"
        elif kind == "nun":
            sprite_key = "nun"
        elif kind == "police" and special in self.sprites:
            sprite_key = special
        if self.sprites.get(sprite_key) is None:
            _draw_person_vector(surface, x + dx, ground_y + dy, kind, frame, jump, scale, special)
            return

        target_h = max(1, int(142 * scale))
        base = self.get_sprite_image(sprite_key, target_h)
        cycle = self.run_cycles.get(sprite_key, []) if sprite_key in ("police", "thief") else []
        if cycle:
            pose = cycle[3] if jump > 0 else cycle[(int(frame) // 6) % len(cycle)]
            ratio = pose.get_width() / max(1, pose.get_height())
            base = pygame.transform.smoothscale(pose, (int(target_h * ratio), target_h))

        sx = sy = 1.0
        tilt = 0.0
        bob = 0.0
        stride_shift = 0.0
        if jump > 0 or vy != 0:
            # no ar: estica ao subir, inclina para frente ao descer
            stretch = max(-1.0, min(1.0, vy / 18.0))
            sy = 1 + 0.07 * stretch
            sx = 1 - 0.05 * stretch
            tilt = -7 + (-9 * stretch)
        elif running:
            phase = frame * 0.30
            bob = abs(math.sin(phase)) * 11 * scale
            stride_shift = math.sin(phase) * 4 * scale
            tilt = -4.5 + math.sin(phase) * 3.4
            sy = 1 + 0.05 * math.cos(phase * 2)
            sx = 1 - 0.035 * math.cos(phase * 2)
        sy *= squash
        sx *= (2 - squash)

        img = base
        if abs(sx - 1) > .004 or abs(sy - 1) > .004:
            img = pygame.transform.smoothscale(base, (max(1, int(base.get_width() * sx)), max(1, int(base.get_height() * sy))))
        total_angle = tilt + angle
        if abs(total_angle) > .2:
            img = pygame.transform.rotozoom(img, total_angle, 1.0)
        if flash > 0:
            img = img.copy()
            add = int(150 * min(1.0, flash))
            img.fill((add, add // 4, add // 4, 0), special_flags=pygame.BLEND_RGB_ADD)
        if alpha < 255:
            img = img.copy()
            img.set_alpha(alpha)

        foot_x = x + 42 * scale + dx + stride_shift
        foot_y = ground_y - jump + dy
        if anchor_shadow:
            height_k = max(0.4, 1 - jump / 260)
            sw = max(30, int(base.get_width() * 0.7 * height_k))
            soft_shadow(surface, int(foot_x), int(ground_y + dy - 3), sw, 16, int(110 * height_k))
        rect = img.get_rect(midbottom=(int(foot_x), int(foot_y - bob)))
        surface.blit(img, rect)

    def avatar(self, key, size):
        """Retrato circular (rosto) recortado do sprite, usado no HUD."""
        def build():
            sprite = self.sprites.get(key)
            surf = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.circle(surf, (24, 36, 56), (size // 2, size // 2), size // 2)
            if sprite is not None:
                sw, sh = sprite.get_size()
                side = int(sw * 0.62)
                crop = pygame.Surface((side, side), pygame.SRCALPHA)
                crop.blit(sprite, (0, 0), pygame.Rect(int(sw * 0.28), 0, side, side))
                crop = pygame.transform.smoothscale(crop, (size - 6, size - 6))
                masked = pygame.Surface((size, size), pygame.SRCALPHA)
                pygame.draw.circle(masked, (255, 255, 255, 255), (size // 2, size // 2), size // 2 - 2)
                tmp = pygame.Surface((size, size), pygame.SRCALPHA)
                tmp.blit(crop, (3, 3))
                tmp.blit(masked, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
                surf.blit(tmp, (0, 0))
            pygame.draw.circle(surf, WHITE, (size // 2, size // 2), size // 2 - 1, 2)
            return surf

        cache_key = (key, size)
        if cache_key not in self._avatars:
            self._avatars[cache_key] = build()

        return self._avatars[cache_key]



def _draw_person_vector(surface, x, ground_y, kind, frame, jump, scale, special):
    """Fallback vetorial caso os PNGs nao sejam encontrados."""
    s = scale
    y = ground_y - jump
    bob = math.sin(frame * 0.32) * 3 if jump == 0 else 0
    y += bob
    s = scale
    if kind == "police":
        skin = (224, 174, 137)
        shirt = (38, 91, 168)
        pants = (28, 43, 75)
        if special == "JIU-JITSU":
            shirt, pants = (238, 239, 242), (224, 226, 230)
        elif special == "MAROMBEIRO":
            shirt, pants = (48, 135, 91), (35, 49, 65)
        elif special == "ANALISTA":
            shirt, pants = (44, 80, 112), (35, 45, 60)
        # sombra
        pygame.draw.ellipse(surface, (18, 22, 30), (x-2*s, ground_y-5*s, 64*s, 12*s))
        # pernas alternadas
        swing = math.sin(frame * 0.42) * 13 if jump == 0 else 3
        pygame.draw.line(surface, pants, (x+24*s, y+58*s), (x+19*s+swing, y+83*s), int(9*s))
        pygame.draw.line(surface, pants, (x+40*s, y+58*s), (x+43*s-swing, y+83*s), int(9*s))
        pygame.draw.line(surface, (28, 29, 36), (x+19*s+swing, y+83*s), (x+31*s+swing, y+84*s), int(7*s))
        pygame.draw.line(surface, (28, 29, 36), (x+43*s-swing, y+83*s), (x+53*s-swing, y+84*s), int(7*s))
        # tronco e bracos
        pygame.draw.rect(surface, shirt, (x+15*s, y+28*s, 38*s, 38*s), border_radius=int(9*s))
        arm_swing = math.sin(frame * 0.42) * 10 if jump == 0 else -8
        pygame.draw.line(surface, shirt, (x+17*s, y+36*s), (x+7*s+arm_swing, y+54*s), int(9*s))
        pygame.draw.line(surface, shirt, (x+50*s, y+36*s), (x+59*s-arm_swing, y+51*s), int(9*s))
        pygame.draw.circle(surface, skin, (int(x+7*s+arm_swing), int(y+55*s)), int(6*s))
        pygame.draw.circle(surface, skin, (int(x+59*s-arm_swing), int(y+52*s)), int(6*s))
        # cabeca
        pygame.draw.circle(surface, skin, (int(x+34*s), int(y+17*s)), int(14*s))
        pygame.draw.arc(surface, (70, 43, 29), (x+21*s, y+3*s, 26*s, 20*s), math.pi, 2*math.pi, max(2, int(5*s)))
        if special == "JIU-JITSU":
            pygame.draw.line(surface, (25, 25, 28), (x+34*s, y+29*s), (x+34*s, y+63*s), int(4*s))
            pygame.draw.polygon(surface, (28, 28, 32), [(x+28*s,y+31*s),(x+34*s,y+43*s),(x+40*s,y+31*s)])
            pygame.draw.rect(surface, (190, 40, 45), (x+25*s, y+59*s, 20*s, 4*s))
        elif special == "MAROMBEIRO":
            pygame.draw.line(surface, (225, 225, 230), (x+9*s, y+45*s), (x+65*s, y+45*s), int(5*s))
            pygame.draw.rect(surface, (80, 85, 95), (x+3*s, y+37*s, 9*s, 17*s))
            pygame.draw.rect(surface, (80, 85, 95), (x+62*s, y+37*s, 9*s, 17*s))
        elif special == "ANALISTA":
            pygame.draw.rect(surface, (30, 35, 45), (x+46*s, y+45*s, 27*s, 20*s), border_radius=3)
            pygame.draw.rect(surface, (95, 190, 220), (x+49*s, y+48*s, 21*s, 13*s))
        else:
            pygame.draw.rect(surface, (22, 39, 78), (x+19*s, y+2*s, 30*s, 7*s), border_radius=3)
            pygame.draw.rect(surface, (22, 39, 78), (x+25*s, y-3*s, 19*s, 8*s), border_radius=3)
            pygame.draw.circle(surface, GOLD, (int(x+34*s), int(y+46*s)), int(4*s))
    else:
        skin = (195, 145, 112)
        pygame.draw.ellipse(surface, (18, 22, 30), (x-2*s, ground_y-5*s, 64*s, 12*s))
        swing = math.sin(frame * .42) * 13
        pygame.draw.line(surface, (35, 35, 42), (x+24*s, y+58*s), (x+18*s+swing, y+83*s), int(9*s))
        pygame.draw.line(surface, (35, 35, 42), (x+40*s, y+58*s), (x+45*s-swing, y+83*s), int(9*s))
        pygame.draw.rect(surface, (48, 48, 55), (x+15*s, y+28*s, 38*s, 38*s), border_radius=int(8*s))
        pygame.draw.circle(surface, skin, (int(x+34*s), int(y+17*s)), int(14*s))
        pygame.draw.rect(surface, (28, 28, 32), (x+18*s, y+3*s, 32*s, 8*s), border_radius=3)
        pygame.draw.rect(surface, (28, 28, 32), (x+23*s, y-3*s, 22*s, 8*s), border_radius=3)
        pygame.draw.line(surface, (25, 25, 28), (x+26*s, y+21*s), (x+42*s, y+21*s), max(2, int(3*s)))



def draw_item(surface, kind, pos, t, angle=0.0, start=None):
    x, y = pos
    if kind == "faixa":
        # faixa: fita ondulante ligada ao ponto de origem
        sx, sy = start or (x - 120, y)
        pts = []
        for i in range(21):
            k = i / 20
            px = sx + (x - sx) * k
            py = sy + (y - sy) * k + math.sin(k * 9 + t * 14) * 14 * math.sin(k * math.pi)
            pts.append((px, py))
        pygame.draw.lines(surface, OUTLINE, False, pts, 13)
        pygame.draw.lines(surface, (24, 24, 30), False, pts, 9)
        pygame.draw.lines(surface, (214, 48, 56), False, pts[-6:], 9)
        pygame.draw.circle(surface, (214, 48, 56), (int(x), int(y)), 8)
    else:
        if kind == "halter":
            surf = pygame.Surface((120, 70), pygame.SRCALPHA)
            pygame.draw.rect(surf, OUTLINE, (22, 28, 76, 14), border_radius=6)
            pygame.draw.rect(surf, (200, 206, 216), (24, 30, 72, 10), border_radius=5)
            for px, w in ((6, 18), (22, 14), (86, 14), (96, 18)):
                hh = 52 if w == 18 else 40
                pygame.draw.rect(surf, OUTLINE, (px - 2, 35 - hh // 2 - 2, w + 4, hh + 4), border_radius=5)
                pygame.draw.rect(surf, (88, 98, 118), (px, 35 - hh // 2, w, hh), border_radius=4)
                pygame.draw.rect(surf, (150, 164, 188), (px + 2, 35 - hh // 2 + 3, 4, hh - 6), border_radius=2)
        elif kind == "luz":
            surf = pygame.Surface((100, 100), pygame.SRCALPHA)
            pygame.draw.circle(surf, (255, 222, 104, 55), (50, 50), 44)
            pygame.draw.circle(surf, (255, 241, 174, 170), (50, 50), 28)
            for a in range(0, 360, 45):
                rad = math.radians(a)
                pygame.draw.line(surf, (255, 226, 112, 210),
                                 (50 + math.cos(rad) * 31, 50 + math.sin(rad) * 31),
                                 (50 + math.cos(rad) * 47, 50 + math.sin(rad) * 47), 4)
            pygame.draw.line(surf, (124, 76, 25), (50, 29), (50, 71), 8)
            pygame.draw.line(surf, (124, 76, 25), (36, 43), (64, 43), 8)
            pygame.draw.line(surf, GOLD, (50, 30), (50, 70), 4)
            pygame.draw.line(surf, GOLD, (37, 43), (63, 43), 4)
        else:  # notebook
            surf = pygame.Surface((110, 90), pygame.SRCALPHA)
            pygame.draw.rect(surf, OUTLINE, (14, 4, 82, 56), border_radius=7)
            pygame.draw.rect(surf, (52, 62, 80), (17, 7, 76, 50), border_radius=5)
            pygame.draw.rect(surf, (86, 196, 228), (22, 12, 66, 40), border_radius=3)
            pygame.draw.line(surf, (255, 255, 255), (30, 22), (52, 22), 3)
            pygame.draw.line(surf, (30, 90, 120), (30, 32), (70, 32), 3)
            pygame.draw.line(surf, (30, 90, 120), (30, 40), (60, 40), 3)
            pygame.draw.rect(surf, OUTLINE, (4, 60, 102, 14), border_radius=5)
            pygame.draw.rect(surf, (186, 194, 206), (6, 62, 98, 10), border_radius=4)
        img = pygame.transform.rotozoom(surf, angle, 1.0)
        surface.blit(img, img.get_rect(center=(int(x), int(y))))
