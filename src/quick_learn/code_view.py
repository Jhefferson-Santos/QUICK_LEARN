import pygame
import re

from .drawing import panel, text
from .visual_config import MUTED

# ---------------------------------------------------------------- Realce de sintaxe
KEYWORDS = {
    "Python": {"def", "return", "if", "elif", "else", "for", "while", "in", "import", "from", "try", "except", "finally", "True", "False", "None",
               "and", "or", "not", "class", "break", "continue", "pass", "with", "as", "raise"},
    "Java": {"int", "double", "String", "boolean", "static", "void", "if", "else", "for", "while", "return", "class", "public", "private", "new",
             "true", "false", "try", "catch", "finally", "System", "char", "long"},
    "C#": {"int", "double", "string", "bool", "static", "void", "if", "else", "for", "while", "return", "class", "public", "private", "new",
           "true", "false", "try", "catch", "finally", "Console", "var", "foreach", "in"},
    "SQL": {"SELECT", "FROM", "WHERE", "INSERT", "INTO", "VALUES", "UPDATE", "DELETE", "JOIN", "INNER", "ON", "AND", "OR", "ORDER", "BY",
            "GROUP", "SET", "CREATE", "TABLE", "AS", "NOT", "NULL", "LEFT", "RIGHT"},
    "API": {"GET", "POST", "PUT", "DELETE", "OK", "Created", "Not", "Found", "Bad", "Request", "Unauthorized", "Server", "Error", "true", "false"},
}
TOKEN_RE = re.compile(r"""(?P<comment>\#.*|//.*|--.*)|(?P<string>"[^"]*"|'[^']*')|(?P<number>\b\d+(?:\.\d+)?\b)|(?P<word>[A-Za-z_]\w*)|(?P<other>.)""")
SYN = {"keyword": (255, 133, 160), "string": (166, 226, 140), "number": (255, 200, 120), "comment": (110, 133, 160),
       "func": (122, 200, 255), "plain": (222, 232, 244), "punct": (150, 168, 192)}


def draw_code_line(surface, line, lang, pos, font):
    x, y = pos
    kws = KEYWORDS.get(lang, set())
    upper_kw = {k.upper() for k in kws} if lang == "SQL" else None
    for m in TOKEN_RE.finditer(line):
        kind, tok = m.lastgroup, m.group()
        color = SYN["plain"]
        if kind == "comment":
            color = SYN["comment"]
        elif kind == "string":
            color = SYN["string"]
        elif kind == "number":
            color = SYN["number"]
        elif kind == "word":
            if (tok.upper() in upper_kw) if upper_kw else (tok in kws):
                color = SYN["keyword"]
            elif line[m.end():m.end() + 1] == "(":
                color = SYN["func"]
        elif kind == "other" and tok in "{}[]();:,=<>+-*/%.":
            color = SYN["punct"]
        img = font.render(tok, True, color)
        surface.blit(img, (x, y))
        x += img.get_width()


def draw_code_window(surface, rect, code, lang, filename, *, code_font, label_font, max_lines=8):
    rect = pygame.Rect(rect)
    
    panel(surface, rect, (9, 16, 29, 250), 12, (58, 80, 108), 1, shadow=True, sheen=False)
    pygame.draw.rect(surface, (20, 31, 50), (rect.x + 1, rect.y + 1, rect.w - 2, 28), border_top_left_radius=11, border_top_right_radius=11)
    
    for i, col in enumerate(((255, 96, 92), (255, 189, 68), (0, 202, 78))):
        pygame.draw.circle(surface, col, (rect.x + 20 + i * 20, rect.y + 15), 6)
    
    text(surface, filename, label_font, MUTED, (rect.centerx, rect.y + 15), True)
    lh = code_font.get_linesize() + 1
    
    for i, line in enumerate(code.splitlines()[:max_lines]):
        text(surface, f"{i + 1}", label_font, (70, 92, 120), (rect.x + 14, rect.y + 41 + i * lh + 2))
        draw_code_line(surface, line, lang, (rect.x + 44, rect.y + 38 + i * lh), code_font)
