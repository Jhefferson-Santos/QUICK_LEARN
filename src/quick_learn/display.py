"""Gerencia a janela e apresenta o quadro desenhado pelo jogo."""

import pygame

from .drawing import cached
from .visual_config import H, W


class GameDisplay:
    def __init__(self):
        self.set_mode(fullscreen=False)
        self.screen = pygame.Surface((W, H)).convert()
        pygame.display.set_caption("Operação Captura | Quick Learn")

    def set_mode(self, *, fullscreen):
        flags = pygame.SCALED | (pygame.FULLSCREEN if fullscreen else pygame.RESIZABLE)
        self.window = pygame.display.set_mode((W, H), flags)

    def present(self, effects, *, shake, flash, fade):
        offset = effects.offset() if shake else (0, 0)
        if any(offset):
            self.window.fill((8, 12, 22))
        self.window.blit(self.screen, offset)

        if flash and effects.flash > 0:
            overlay = pygame.Surface((W, H))
            overlay.fill(effects.flash_color)
            overlay.set_alpha(int(255 * effects.flash * 0.55))
            self.window.blit(overlay, (0, 0))

        if fade > 0:
            overlay = pygame.Surface((W, H))
            overlay.set_alpha(int(255 * fade))
            self.window.blit(overlay, (0, 0))
            fade = max(0.0, fade - 0.09)

        pygame.display.flip()
        return fade


def dim(surface, alpha):
    overlay = cached(("dim", alpha), lambda: _make_dim(alpha))
    surface.blit(overlay, (0, 0))


def _make_dim(alpha):
    surface = pygame.Surface((W, H), pygame.SRCALPHA)
    surface.fill((6, 10, 22, alpha))
    return surface
