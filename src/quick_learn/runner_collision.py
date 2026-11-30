"""Detecta o contato com obstáculos durante o salto da corrida."""

from .game_config import RUNNER_PLAYER_FOOT_X


PLAYER_LEFT = RUNNER_PLAYER_FOOT_X - 20
PLAYER_RIGHT = RUNNER_PLAYER_FOOT_X + 20

# Cada faixa descreve a borda esquerda, a borda direita e a altura acima do chão.
# As faixas acompanham o corpo dos obstáculos desenhados em scene.draw_obstacle.
OBSTACLE_PROFILES = {
    "BURACO": ((10, 80, 0),),
    "CONE": ((-4, 60, 8), (6, 50, 34), (16, 40, 60), (24, 32, 75)),
    "CACHORRO": ((-7, 85, 52), (0, 35, 66), (23, 32, 82), (79, 96, 56)),
    "LIXEIRA": ((-2, 60, 68), (22, 36, 76)),
    "MURO": ((-6, 82, 88),),
    "CARRO": ((0, 124, 50), (40, 102, 61), (50, 92, 74)),
    "BARREIRA": ((-2, 86, 64), (34, 50, 81)),
}


def obstacle_contact(kind, x, speed, previous_jump, jump):
    """Avalia o contato a partir de x e da altura no início do quadro."""
    profile = OBSTACLE_PROFILES[kind]
    jump_delta = jump - previous_jump
    for left, right, height in profile:
        # Calcula a parte do quadro em que a faixa cruza a área dos pés.
        overlap_start = max(0.0, (x + left - PLAYER_RIGHT) / speed)
        overlap_end = min(1.0, (x + right - PLAYER_LEFT) / speed)
        if overlap_start <= overlap_end:
            height_at_start = previous_jump + jump_delta * overlap_start
            height_at_end = previous_jump + jump_delta * overlap_end
            if min(height_at_start, height_at_end) <= height:
                return "hit"

    trailing_edge = x + max(right for _, right, _ in profile)
    if trailing_edge >= PLAYER_LEFT >= trailing_edge - speed:
        return "clear"
    return None
