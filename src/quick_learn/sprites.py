import os
import pygame


ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


def load_sprite(filename):
    path = os.path.join(ASSET_DIR, filename)
    try:
        return pygame.image.load(path).convert_alpha()
    except (pygame.error, FileNotFoundError):
        return None

def load_sprites():
    return {
        "police": load_sprite("policial_corrida.png"),
        "police_victory": load_sprite("policial_vitoria.png"),
        "thief": load_sprite("ladrao.png"),
        "JIU-JITSU-F": load_sprite("jiu_jitsu_feminina.png"),
        "JIU-JITSU-M": load_sprite("jiu_jitsu_masculino_final.png"),
        "MAROMBEIRO": load_sprite("marombeiro_novo.png"),
        "MAROMBEIRA": load_sprite("marombeira.png"),
        "ANALISTA": load_sprite("analista_ti_final_alianca.png"),
        "nun": load_sprite("religiosa_jovem.png"),
    }


# Ciclos de corrida em 6 poses, armazenados em uma unica spritesheet (opcional).
def load_run_cycles():
    path = os.path.join(ASSET_DIR, "corrida_spritesheet.png")
    try:
        sheet = pygame.image.load(path).convert_alpha()
        cell_w, cell_h = sheet.get_width() // 6, sheet.get_height() // 2
        cycles = {"police": [], "thief": []}
        for key, row in (("police", 0), ("thief", 1)):
            for col in range(6):
                rect = pygame.Rect(col * cell_w, row * cell_h, cell_w, cell_h)
                cycles[key].append(sheet.subsurface(rect).copy())
        return cycles
    except (pygame.error, FileNotFoundError, ZeroDivisionError):
        return {"police": [], "thief": []}
