import math
import random

import pygame

from .drawing import draw_star, ease_out
from .visual_config import CYAN, GOLD, H, LIME, PINK, PURPLE, W, WHITE


class Effects:
    def __init__(self, default_font):
        self.particles = []
        self.floaters = []
        self.rings = []
        self.shake = 0.0
        self.flash = 0.0
        self.flash_color = (255, 255, 255)
        self.default_font = default_font

    def burst(self, x, y, color, count=14, speed=6.0, gravity=0.25, size=5, life=34):
        for _ in range(count):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(speed * .3, speed)
            self.particles.append([x, y, math.cos(ang) * spd, math.sin(ang) * spd - 1.5, life, life, color, random.uniform(size * .5, size), gravity, "dot"])

    def stars(self, x, y, count=8, color=GOLD):
        for _ in range(count):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(2.5, 6.5)
            self.particles.append([x, y, math.cos(ang) * spd, math.sin(ang) * spd - 2, 44, 44, color, random.uniform(6, 11), 0.18, "star"])

    def dust(self, x, y, count=2, color=(205, 198, 185)):
        for _ in range(count):
            self.particles.append([x + random.uniform(-6, 6), y + random.uniform(-3, 2), random.uniform(-2.8, -0.6), random.uniform(-1.2, -0.1),
                                   random.randint(16, 26), 26, color, random.uniform(3, 7), -0.01, "puff"])

    def confetti(self, count=3):
        palette = [GOLD, CYAN, LIME, PINK, (255, 255, 255), PURPLE]
        for _ in range(count):
            self.particles.append([random.uniform(0, W), -12, random.uniform(-1.2, 1.2), random.uniform(1.5, 3.5), 200, 200,
                                   random.choice(palette), random.uniform(5, 9), 0.02, "paper"])

    def pop_text(self, value, x, y, color=GOLD, font=None, life=55):
        self.floaters.append([value, x, y, life, life, color, font or self.default_font])

    def ring(self, x, y, color=WHITE, max_r=90, life=22):
        self.rings.append([x, y, 0, max_r, life, life, color])

    def kick(self, amount=10.0):
        self.shake = max(self.shake, amount)

    def flash_screen(self, color=(255, 255, 255), amount=0.6):
        self.flash = amount
        self.flash_color = color

    def update(self):
        alive = []
        for p in self.particles:
            p[0] += p[2]
            p[1] += p[3]
            p[3] += p[8]
            p[4] -= 1
            if p[9] == "paper":
                p[2] += math.sin(p[4] * .2) * .08
            if p[4] > 0 and p[1] < H + 30:
                alive.append(p)
        self.particles = alive
        for f in self.floaters:
            f[2] -= 1.1
            f[3] -= 1
        self.floaters = [f for f in self.floaters if f[3] > 0]
        for r in self.rings:
            r[4] -= 1
        self.rings = [r for r in self.rings if r[4] > 0]
        self.shake *= 0.86
        if self.shake < 0.3:
            self.shake = 0.0
        self.flash = max(0.0, self.flash - 0.04)

    def draw(self, surface):
        for x, y, t, max_r, life, total, color in self.rings:
            k = 1 - life / total
            pygame.draw.circle(surface, color, (int(x), int(y)), int(max_r * ease_out(k)), max(1, int(5 * (1 - k))))
        for p in self.particles:
            x, y, _, _, life, total, color, size, _, kind = p
            k = life / total
            if kind == "puff":
                s = int(size * (2 - k))
                puff = pygame.Surface((s * 2, s * 2), pygame.SRCALPHA)
                pygame.draw.circle(puff, (*color, int(120 * k)), (s, s), s)
                surface.blit(puff, (x - s, y - s))
            elif kind == "star":
                draw_star(surface, x, y, size * (0.6 + 0.4 * k), color)
            elif kind == "paper":
                w = max(2, int(abs(math.sin(life * .15)) * size))
                pygame.draw.rect(surface, color, (x, y, w, size))
            else:
                pygame.draw.circle(surface, color, (int(x), int(y)), max(1, int(size * k)))
        for value, x, y, life, total, color, font in self.floaters:
            k = life / total
            img = font.render(value, True, color)
            out = font.render(value, True, (8, 14, 26))
            scale = 1 + 0.35 * max(0, (k - 0.8) * 5)
            if scale != 1:
                img = pygame.transform.smoothscale(img, (int(img.get_width() * scale), int(img.get_height() * scale)))
                out = pygame.transform.smoothscale(out, img.get_size())
            img.set_alpha(int(255 * min(1, k * 2.2)))
            out.set_alpha(int(255 * min(1, k * 2.2)))
            rect = img.get_rect(center=(x, y))
            for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (0, 3)):
                surface.blit(out, rect.move(dx, dy))
            surface.blit(img, rect)

    def offset(self):
        if self.shake <= 0:
            return (0, 0)
        return (int(random.uniform(-self.shake, self.shake)), int(random.uniform(-self.shake, self.shake)))
