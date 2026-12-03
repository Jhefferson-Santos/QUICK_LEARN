import pygame

from .code_view import draw_code_window
from .drawing import lighten, panel, text, wrap_lines
from .visual_config import CYAN, GOLD, MUTED, WHITE
from .widgets import draw_icon


class LessonView:
    def __init__(self, *, widgets, body_font, heading_font, code_font):
        self.widgets = widgets
        self.body_font = body_font
        self.heading_font = heading_font
        self.code_font = code_font

    def draw(self, surface, rect, language, index, *, lessons, style, hint="learn"):
        """Visao de licoes compartilhada pela tela APRENDER e pela biblioteca da partida."""
        rect = pygame.Rect(rect)
        index = max(0, min(index, len(lessons) - 1))
        topic, description, sample, note, url = lessons[index]
        accent = style[0]
        
        # lista de modulos
        n = len(lessons)
        step = min(62, (rect.h - 4) // max(1, n))
        module_rects = []
        for i, lesson in enumerate(lessons):
            r = pygame.Rect(rect.x, rect.y + i * step, 250, step - 6)
            module_font = self.widgets.tiny if n > 8 or len(lesson[0]) > 20 else self.widgets.small
            self.widgets.button(surface, r, lesson[0], lighten(accent, .25), index==i, module_font, number=i + 1)
            module_rects.append((r, i))
        
        # conteudo
        cx = rect.x + 270
        cw = rect.w - 270
        content = pygame.Rect(cx, rect.y, cw, rect.h)
        panel(surface, content, (24, 38, 58, 238), 18, (72, 101, 132), 1)
        pygame.draw.rect(surface, accent, (cx, rect.y + 16, 6, 40), border_radius=3)
        text(surface, f"{language}  ›  {topic}", self.heading_font, WHITE, (cx + 24, rect.y + 14), shadow=True)
        y = rect.y + 66
        for line in wrap_lines(description, self.body_font, cw - 56)[:3]:
            text(surface, line, self.body_font, (214, 226, 240), (cx + 24, y))
            y += 30
        lines = sample.splitlines()[:8]
        lh = self.code_font.get_linesize() + 1
        code_h = 44 + len(lines) * lh
        code_rect = pygame.Rect(cx + 24, y + 8, cw - 48, code_h)
        draw_code_window(surface, code_rect, sample, language, f"exemplo.{style[3]}", code_font=self.code_font, label_font=self.widgets.tiny)
        y = code_rect.bottom + 16
        draw_icon(surface, "bulb", (cx + 38, y + 14), 26, GOLD)
        for line in wrap_lines(note, self.widgets.small, cw - 100)[:3]:
            text(surface, line, self.widgets.small, (255, 224, 150), (cx + 62, y))
            y += 24
        
        # rodape
        fy = rect.bottom - 40
        text(surface, f"MÓDULO {index + 1} DE {n}", self.widgets.tiny, MUTED, (cx + 24, fy + 4))
        for i in range(n):
            pygame.draw.circle(surface, CYAN if i == index else (60, 80, 106), (cx + 24 + 150 + i * 16, fy + 12), 5)
        if hint == "study":
            self.widgets.keycap(surface, "←", (cx + cw - 470, fy + 12), self.widgets.small, 30)
            self.widgets.keycap(surface, "→", (cx + cw - 434, fy + 12), self.widgets.small, 30)
            text(surface, "lição", self.widgets.tiny, MUTED, (cx + cw - 412, fy + 4))
        self.widgets.keycap(surface, "W", (cx + cw - 230, fy + 12), self.widgets.tiny, 30)
        text(surface, "abrir referência online", self.widgets.tiny, MUTED, (cx + cw - 208, fy + 4))
        return module_rects
