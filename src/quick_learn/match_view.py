"""Desenha a corrida, os desafios, a biblioteca e o resultado."""

import math

import pygame

from .challenges import SPECIALS, special_dialogue
from .characters import draw_item
from .display import dim
from .drawing import (
    draw_glow,
    draw_star,
    ease_in_out,
    ease_out,
    lighten,
    mix,
    panel,
    text,
    title_text,
    wrap_lines,
)
from .game_config import (
    DIFF_INFO,
    LANG_STYLE,
    LANGUAGES,
    MAP_LABEL,
    RUNNER_PLAYER_FOOT_X,
    RUNNER_PLAYER_SCALE,
    RUNNER_PLAYER_X,
)
from .match_stats import CAPTURE_GOAL, MAX_SCORE
from .scene import GROUND_Y, draw_bg, draw_obstacle
from .study_content import STUDY
from .visual_config import CYAN, GOLD, GREEN, INK, LIME, MUTED, OUTLINE, PURPLE, RED, WHITE
from .widgets import draw_coin, draw_heart, draw_icon, fit_font, mouse_pos


def _draw_hud(game):
    screen = game.display.screen
    fonts = game.fonts
    diff = DIFF_INFO[game.difficulty]
    # mapa + dificuldade
    panel(screen, (24, 14, 330, 60), (13, 24, 42, 215), 18, (68, 91, 120), 1)
    pygame.draw.rect(screen, diff["color"], (36, 26, 6, 36), border_radius=3)
    text(screen, MAP_LABEL[game.difficulty], fonts.bold, WHITE, (54, 20), shadow=True)
    game.widgets.pill(screen, (54, 48, 78, 20), diff["label"], diff["color"], fonts.tiny, INK)
    game.widgets.draw_lang_badge(screen, game.selected_language, (316, 44), 36)
    # pontuacao e meta
    panel(screen, (370, 14, 540, 60), (13, 24, 42, 215), 18, (68, 91, 120), 1)
    draw_coin(screen, 398, 44, 15)
    text(screen, "PONTOS", fonts.tiny, MUTED, (422, 18))
    shown = int(round(game.score_disp))
    num = text(screen, str(shown), fonts.heading, GOLD, (420, 30), shadow=True)
    text(screen, f"/{MAX_SCORE}", fonts.small, MUTED, (num.right + 4, 44))
    bx, by, bw, bh = 560, 44, 320, 14
    pygame.draw.rect(screen, (30, 44, 66), (bx, by, bw, bh), border_radius=7)
    fill = int(bw * min(1.0, game.score_disp / MAX_SCORE))
    reached = game.score_disp >= CAPTURE_GOAL
    if fill > 0:
        pygame.draw.rect(screen, GOLD if reached else CYAN, (bx, by, fill, bh), border_radius=7)
        pygame.draw.rect(screen, lighten(GOLD if reached else CYAN, .45), (bx + 4, by + 2, max(0, fill - 8), 3), border_radius=2)
    goal_x = bx + int(bw * CAPTURE_GOAL / MAX_SCORE)
    pygame.draw.line(screen, WHITE, (goal_x, by - 6), (goal_x, by + bh + 6), 2)
    text(screen, f"META {CAPTURE_GOAL}" + ("  ✔" if reached else ""), fonts.tiny, LIME if reached else WHITE, (goal_x, 27), True)
    pygame.draw.rect(screen, (90, 110, 140), (bx, by, bw, bh), 1, border_radius=7)
    # vidas
    panel(screen, (926, 14, 170, 60), (13, 24, 42, 215), 18, (68, 91, 120), 1)
    for i in range(3):
        anim = game.heart_anim.get(i, 0)
        pulse = (anim / 34) * 0.55 if anim else 0.0
        draw_heart(screen, 966 + i * 46, 45, 34, i < game.stats.lives, pulse if i >= game.stats.lives else 0.0)
    # fase
    panel(screen, (1110, 14, 146, 60), (13, 24, 42, 215), 18, (68, 91, 120), 1)
    text(screen, "FASE", fonts.tiny, MUTED, (1183, 20), True)
    text(screen, f"{min(game.q_index + 1, 10)}/10", fonts.bold, WHITE, (1183, 46), True, shadow=True)


def _draw_hint_chips(game):
    screen = game.display.screen
    fonts = game.fonts
    panel(screen, (24, 86, 340, 40), (13, 24, 42, 200), 20, None, 0, shadow=False)
    game.widgets.keycap(screen, "ESPAÇO", (78, 106), fonts.tiny, 62)
    text(screen, "ou", fonts.tiny, MUTED, (126, 98))
    game.widgets.keycap(screen, "↑", (160, 106), fonts.small, 30)
    text(screen, "PULAR OBSTÁCULOS", fonts.tiny, WHITE, (186, 98))
    panel(screen, (1006, 86, 250, 40), (13, 24, 42, 200), 20, None, 0, shadow=False)
    game.widgets.keycap(screen, "L", (1034, 106), fonts.tiny, 30)
    text(screen, "BIBLIOTECA", fonts.tiny, WHITE, (1056, 98))
    game.widgets.pill(screen, (1160, 94, 84, 24), f"BÔNUS {game.stats.bonuses}", (146, 108, 24), fonts.tiny, WHITE)
    panel(screen, (544, 86, 192, 30), (13, 24, 42, 190), 15, None, 0, shadow=False)
    game.widgets.keycap(screen, "P", (568, 101), fonts.tiny, 24)
    text(screen, "PAUSA", fonts.tiny, WHITE, (586, 93))
    game.widgets.keycap(screen, "M", (654, 101), fonts.tiny, 24)
    text(screen, "SOM", fonts.tiny, WHITE, (672, 93))


def _thief_x(game):
    return 1050 - min(game.score_disp, MAX_SCORE) * 1.65


def _draw_track(game):
    """Barra de perseguicao: o policial se aproxima do ladrao a cada fase."""
    screen = game.display.screen
    x0, x1, y = 330, 950, 690
    panel(screen, (x0 - 60, y - 22, x1 - x0 + 120, 44), (9, 16, 30, 205), 22, None, 0, shadow=False)
    pygame.draw.rect(screen, (34, 50, 72), (x0, y - 5, x1 - x0, 10), border_radius=5)
    frac = min(1.0, game.q_index / 10)
    pygame.draw.rect(screen, CYAN, (x0, y - 5, int((x1 - x0) * frac), 10), border_radius=5)
    for i in range(1, 11):
        cx = x0 + int((x1 - x0) * i / 10)
        special = i in SPECIALS
        if special:
            draw_star(screen, cx, y, 9, GOLD if i <= game.q_index else (120, 104, 60), OUTLINE)
        else:
            pygame.draw.circle(screen, WHITE if i <= game.q_index else (70, 90, 118), (cx, y), 4)
    screen.blit(game.characters.avatar(game.selected_player, 34), (x0 - 52 + int((x1 - x0) * frac), y - 17))
    screen.blit(game.characters.avatar("thief", 34), (x1 + 18, y - 17))


def draw_runner(game, characters=True, ui=True, track=True):
    screen = game.display.screen
    running = game.state == "runner" and not game.reduced_motion
    draw_bg(screen, game.difficulty, game.runner_scroll, game.tick, speed_lines=running)
    if ui:
        _draw_hud(game)
        if track:
            _draw_hint_chips(game)
            _draw_track(game)
    if not characters:
        return
    for kind, x in game.obstacles:
        draw_obstacle(screen, kind, x, GROUND_Y, game.tick)
    in_air = game.jump_y > 0
    game.characters.draw_person(
        screen, RUNNER_PLAYER_X, GROUND_Y, "police", game.tick, game.jump_y, RUNNER_PLAYER_SCALE,
        game.selected_player, vy=game.jump_v if in_air else 0.0,
        squash=game.land_squash, flash=game.hit_flash, running=running,
    )
    tx = _thief_x(game)
    game.characters.draw_person(screen, tx, GROUND_Y, "thief", game.tick + 9, 0, .95, running=running)
    if ui:
        game.widgets.draw_name_tag(screen, int(RUNNER_PLAYER_FOOT_X), GROUND_Y + 22, game.player_label(), CYAN)
        game.widgets.draw_name_tag(screen, int(tx + 42 * .95), GROUND_Y + 22, "LADRÃO", RED)


def option_rect(i):
    return pygame.Rect(292, 312 + i * 54, 696, 46)


def draw_question(game):
    screen = game.display.screen
    fonts = game.fonts
    draw_runner(game)
    dim(screen, 28)
    lang, question, options, correct = game.current
    special = game.current_special()
    accent = GOLD if special else CYAN
    card = pygame.Rect(250, 132, 780, 440)
    panel(screen, card, (12, 22, 40, 184), 24, accent, 3)
    game.widgets.draw_lang_badge(screen, lang, (292 + 16, 168), 34)
    text(screen, lang.upper(), fonts.bold, WHITE, (336, 152), shadow=True)
    # progresso das 10 perguntas
    for i in range(10):
        cx = 786 + i * 24
        n = i + 1
        if n in SPECIALS:
            draw_star(screen, cx, 168, 10, GOLD if n <= game.q_index else (100, 88, 52), OUTLINE if n == game.q_index + 1 else None)
        else:
            col = CYAN if n <= game.q_index else (46, 66, 92)
            pygame.draw.circle(screen, col, (cx, 168), 6)
        if n == game.q_index + 1:
            pygame.draw.circle(screen, WHITE, (cx, 168), 11, 2)
    if special:
        game.widgets.pill(screen, (292, 192, 330, 24), f"ESPECIAL +1 BÔNUS  ·  {special[0]}", (122, 78, 160), fonts.tiny)
        text(screen, f"PERGUNTA {game.q_index + 1} DE 10", fonts.tiny, MUTED, (650, 197))
    else:
        text(screen, f"PERGUNTA {game.q_index + 1} DE 10   ·   DESAFIO DE PROGRAMAÇÃO", fonts.tiny, MUTED, (292, 197))
    wrap_w = 560 if special else 690
    question_font = fonts.bold
    lines = wrap_lines(question, question_font, wrap_w)
    if len(lines) > 2:
        question_font = fonts.question_compact
        lines = wrap_lines(question, question_font, wrap_w)
    for i, line in enumerate(lines[:2]):
        text(screen, line, question_font, WHITE, (292, 226 + i * 34), shadow=True)
    if special:
        draw_glow(screen, (930, 262), 90, GOLD, .9)
        game.characters.draw_person(screen, 892, 322, "police", game.tick, 0, .8, game.selected_player)
    for i, option in enumerate(options):
        rect = option_rect(i)
        hov = rect.collidepoint(mouse_pos())
        if game.answered and i == correct:
            fill, border = (39, 133, 104, 205), GREEN
        elif game.answered and game.selected == i:
            fill, border = (142, 48, 62, 215), RED
        elif hov:
            fill, border = (48, 104, 134, 205), accent
        else:
            fill, border = (30, 62, 86, 178), (82, 118, 143)
        r = rect.move(6 if hov else 0, 0)
        panel(screen, r, fill, 12, border, 2, shadow=False, sheen=False)
        pygame.draw.circle(screen, accent if hov or game.selected == i else (92, 128, 156), (r.x + 28, r.centery), 15)
        text(screen, str(i + 1), fonts.small, INK, (r.x + 28, r.centery), True)
        text(screen, option, fonts.body, WHITE, (r.x + 56, r.centery - 13))
    game.widgets.keycap(screen, "1", (300, 492), fonts.tiny, 26)
    game.widgets.keycap(screen, "2", (330, 492), fonts.tiny, 26)
    game.widgets.keycap(screen, "3", (360, 492), fonts.tiny, 26)
    text(screen, "ou clique na resposta", fonts.tiny, MUTED, (382, 484))
    game.widgets.keycap(screen, "L", (790, 492), fonts.tiny, 26)
    text(screen, f"consultar estudo (bônus: {game.stats.bonuses})", fonts.tiny, MUTED, (812, 484))
    if game.answered:
        feedback_color = GREEN if game.answer_correct else RED
        panel(screen, (292, 526, 696, 34), (8, 18, 32, 175), 12, feedback_color, 2, shadow=False, sheen=False)
        feedback_font = fit_font(game.feedback, 650, 17, 13, True)
        text(screen, game.feedback, feedback_font, feedback_color, (640, 543), True, shadow=True)
    if game.study_message:
        text(screen, game.study_message, fonts.small, GOLD, (640, 590), True, shadow=True)


def _impact(game, special, hit_pos, hurt_pos):
    if game._impact_fired:
        return
    game._impact_fired = True
    if game.answer_correct:
        game.effects.stars(hit_pos[0], hit_pos[1], 12)
        game.effects.ring(hit_pos[0], hit_pos[1], GOLD, 110, 24)
        game.effects.kick(9 if special else 4)
        game.effects.flash_screen((255, 240, 190), .35)
        game.effects.pop_text(
            "+1 BÔNUS" if special else "+10", hit_pos[0], hit_pos[1] - 80,
            GOLD, game.fonts.huge, 70,
        )
    else:
        game.effects.stars(hurt_pos[0], hurt_pos[1], 10, RED)
        game.effects.ring(hurt_pos[0], hurt_pos[1], RED, 100, 24)
        game.effects.kick(15)
        game.effects.flash_screen((255, 70, 70), .4)
        game.effects.pop_text(
            "-1 VIDA", hurt_pos[0], hurt_pos[1] - 190, RED, game.fonts.title, 70,
        )


def draw_action(game):
    screen = game.display.screen
    fonts = game.fonts
    draw_runner(game, characters=False, track=False)
    dim(screen, 125)
    special = game.current_special()
    now = pygame.time.get_ticks()
    t = max(0.0, min(1.0, (now - game.action_start) / max(1, game.action_duration)))
    good = game.answer_correct
    ground = 540
    scale = 1.55
    px0, tx0 = 250, 770
    pfoot, tfoot = px0 + 42 * scale, tx0 + 42 * scale
    p_hand = (pfoot + 60, ground - 125)
    t_hand = (tfoot - 55, ground - 125)
    p_dx = t_dx = 0.0
    p_ang = t_ang = 0.0
    p_jump = t_jump = 0.0
    p_flash = t_flash = 0.0
    item_pos = None
    item_angle = 0.0
    item_start = None
    # rotina de tempos
    if special:
        kind = special[2]
        if good:
            wind = ease_in_out(t / 0.2) if t < .2 else 1.0
            p_ang = 7 * wind if t < .22 else 0
            fly = (t - .2) / .3
            if .2 <= t < .5:
                k = ease_in_out(fly)
                item_pos = (p_hand[0] + (t_hand[0] - p_hand[0]) * k, p_hand[1] - math.sin(math.pi * k) * 70)
                item_angle = -t * 900
                item_start = p_hand
                p_dx = 30 * k
            if t >= .5:
                _impact(game, special, (t_hand[0], t_hand[1]), (pfoot, ground))
                k = ease_out((t - .5) / .3)
                t_dx = 80 * k
                t_ang = -18 * k
                t_flash = max(0.0, 1 - (t - .5) * 5)
                p_dx = 30 * (1 - k)
                p_jump = abs(math.sin((t - .5) * 12)) * 22 * (1 - t)
        else:
            if .2 <= t < .5:
                k = ease_in_out((t - .2) / .3)
                item_pos = (t_hand[0] + (p_hand[0] - t_hand[0]) * k, t_hand[1] - math.sin(math.pi * k) * 60)
                item_angle = t * 900
                item_start = t_hand
                t_dx = -40 * k
            if t >= .5:
                _impact(game, special, (t_hand[0], t_hand[1]), (pfoot + 20, ground - 100))
                k = ease_out((t - .5) / .25)
                p_dx = -60 * k
                p_ang = 16 * k
                p_flash = max(0.0, 1 - (t - .5) * 4)
                t_dx = -40 * (1 - k)
                t_jump = abs(math.sin((t - .5) * 14)) * 16
                item_pos = (p_hand[0] - 40 * k, p_hand[1] + 50 * k)
                item_angle = 40
                item_start = None
    else:
        if good:
            k = ease_out(t / .6)
            p_dx = 70 * k
            p_jump = math.sin(math.pi * min(1.0, t / .6)) * 60
            if t > .35:
                _impact(game, None, (pfoot + p_dx, ground - 110), (pfoot, ground))
        else:
            ox = 1100 - (1100 - (pfoot + 30)) * ease_in_out(t / .38)
            if t < .42:
                draw_obstacle(screen, game.hit_obstacle, ox, ground, game.tick, 1.25)
            else:
                _impact(game, None, (pfoot, ground), (pfoot + 10, ground - 100))
                k = ease_out((t - .42) / .25)
                p_dx = -55 * k
                p_ang = 14 * k
                p_flash = max(0.0, 1 - (t - .42) * 4)

    # ---- personagens
    game.characters.draw_person(screen, px0, ground, "police", game.tick, p_jump, scale, game.selected_player,
                angle=p_ang, dx=p_dx, flash=p_flash, running=False)
    game.characters.draw_person(screen, tx0, ground, "thief", game.tick, t_jump, scale, angle=t_ang, dx=t_dx, flash=t_flash, running=False)
    if not good and t > .5:
        # estrelas tontas girando
        for i in range(3):
            a = game.tick * .15 + i * math.tau / 3
            draw_star(screen, pfoot + p_dx + math.cos(a) * 36, ground - 235 + math.sin(a) * 9, 8, GOLD, OUTLINE)
    if item_pos and special:
        draw_item(screen, special[2], item_pos, t, item_angle, item_start)
    elif special and not good and t >= .5:
        draw_item(screen, special[2], item_pos or (p_hand[0] - 40, p_hand[1] + 50), t, 40)
    # ---- falas
    if special:
        shout = special_dialogue(game.selected_player, special)
        if good and .10 < t < .92:
            game.widgets.speech_bubble(screen, (pfoot, ground - 285), shout[0], (pfoot + 10, ground - 215), fonts.body, 300, pop=ease_out((t - .10) * 8))
        if not good and t > .42:
            game.widgets.speech_bubble(screen, (pfoot, ground - 295), shout[1], (pfoot + 8, ground - 220),
                          fonts.body, 390, pop=ease_out((t - .42) * 7))
    # ---- banner
    title = "ACERTOU!" if good else "RESPOSTA INCORRETA!"
    colour = LIME if good else RED
    slide = (1 - ease_out(t * 7)) * -50
    if good:
        ray = pygame.Surface((700, 700), pygame.SRCALPHA)
        for i in range(14):
            a0 = game.tick * .01 + i * math.tau / 14
            pygame.draw.polygon(ray, (255, 226, 130, 34), [(350, 350), (350 + math.cos(a0) * 340, 350 + math.sin(a0) * 340),
                                                          (350 + math.cos(a0 + .12) * 340, 350 + math.sin(a0 + .12) * 340)])
        screen.blit(ray, (290, -160))
    title_text(screen, title, fonts.title if not good else fonts.huge, colour, (640, 190 + slide), thick=4)
    # ---- legenda
    panel(screen, (170, 590, 940, 96), (12, 22, 40, 240), 20, GOLD if good else RED, 3)
    if special:
        game.widgets.pill(screen, (200, 576, 340, 28), f"{special[1].upper()}  ·  RECOMPENSA: 1 BÔNUS", (122, 78, 160), fonts.tiny)
    for i, line in enumerate(wrap_lines(game.action_label, fonts.body, 880)[:2]):
        text(screen, line, fonts.body, WHITE, (640, 614 + i * 28), True, shadow=True)
    text(screen, "A perseguição continua…", fonts.small, MUTED, (640, 668), True)


def draw_study(game):
    screen = game.display.screen
    fonts = game.fonts
    draw_bg(screen, game.difficulty, game.runner_scroll, game.tick)
    dim(screen, 150)
    _draw_hud(game)
    remaining = max(0, (game.study_until - pygame.time.get_ticks()) / 1000)
    panel(screen, (60, 90, 1160, 606), (12, 22, 40, 246), 24, CYAN, 3)
    draw_icon(screen, "book", (104, 126), 44, CYAN)
    text(screen, "BIBLIOTECA DE ESTUDOS", fonts.heading, WHITE, (140, 106), shadow=True)
    urgent = remaining < 5
    tcol = RED if urgent and int(remaining * 4) % 2 == 0 else GOLD
    draw_icon(screen, "clock", (962, 126), 26, tcol)
    text(screen, f"{remaining:04.1f}s", fonts.heading, tcol, (984, 106), shadow=True)
    pygame.draw.rect(screen, (30, 44, 66), (90, 150, 1100, 8), border_radius=4)
    pygame.draw.rect(screen, RED if urgent else GOLD, (90, 150, int(1100 * remaining / 20), 8), border_radius=4)
    game.study_tabs = []
    for i, lang in enumerate(LANGUAGES):
        rect = pygame.Rect(90 + i * 222, 168, 206, 46)
        game.widgets.button(screen, rect, lang, LANG_STYLE[lang][0], game.study_language == lang, fonts.small, badge=lang)
        game.study_tabs.append((rect, lang))
    game.study_index = max(0, min(game.study_index, len(STUDY[game.study_language]) - 1))
    game.study_modules = game.draw_lesson_view((90, 232, 1100, 442), game.study_language, game.study_index, "study")
    return remaining


def draw_result(game):
    screen = game.display.screen
    fonts = game.fonts
    win = game.result_win
    st = game.state_tick
    draw_bg(screen, game.difficulty, game.tick * 0.6, game.tick)
    dim(screen, 150 if win else 185)
    ground = 505
    if win:
        if game.tick % 3 == 0 and not game.reduced_motion:
            game.effects.confetti(2)
        draw_glow(screen, (640, 330), 330, GOLD, .8)
        slide = (1 - ease_out(st / 18)) * -60
        title_text(screen, "LADRÃO CAPTURADO!", fonts.huge, LIME, (640, 80 + slide), thick=4)
        # Cena final: policial parado e sorrindo, religiosa jovem e ladrão na cela.
        game.characters.draw_person(screen, 200, ground, "police_victory", game.tick, 0, 1.45, running=False)
        game.characters.draw_person(screen, 480, ground, "nun", game.tick, 0, 1.45, running=False)
        cell = pygame.Rect(760, 238, 252, 298)
        panel(screen, cell, (7, 13, 24, 220), 8, (118, 132, 152), 4, shadow=True, sheen=False)
        pygame.draw.rect(screen, (20, 29, 42), cell.inflate(-12, -12), border_radius=3)
        game.characters.draw_person(screen, 810, ground, "thief", game.tick, 0, 1.3, running=False, angle=-4)
        bar_color = (172, 184, 200)
        for bx in range(cell.left + 12, cell.right - 5, 34):
            pygame.draw.line(screen, (60, 70, 84), (bx + 3, cell.top + 7), (bx + 3, cell.bottom - 7), 8)
            pygame.draw.line(screen, bar_color, (bx, cell.top + 7), (bx, cell.bottom - 7), 5)
        pygame.draw.line(screen, bar_color, (cell.left + 7, cell.top + 75), (cell.right - 7, cell.top + 75), 7)
        pygame.draw.line(screen, bar_color, (cell.left + 7, cell.bottom - 58), (cell.right - 7, cell.bottom - 58), 7)
        pygame.draw.rect(screen, GOLD, (cell.centerx - 13, cell.centery - 9, 26, 24), border_radius=5)
        pygame.draw.circle(screen, INK, (cell.centerx, cell.centery), 4)
        pop = ease_out((st - 20) / 14)
        game.widgets.speech_bubble(screen, (604, 188), "Você precisa de Deus pra sair dessa vida.", (558, 292), fonts.body, 430, pop=pop)
        game.widgets.draw_name_tag(screen, 200 + int(42 * 1.45), ground + 20, "POLICIAL", CYAN)
        game.widgets.draw_name_tag(screen, 480 + int(42 * 1.45), ground + 20, "RELIGIOSA", PURPLE)
        game.widgets.draw_name_tag(screen, cell.centerx, ground + 20, "LADRÃO PRESO", RED)
    else:
        title_text(screen, "O LADRÃO ESCAPOU!", fonts.huge, RED, (640, 80), thick=4)
        text(screen, game.result_reason, fonts.body, MUTED, (640, 128), True, shadow=True)
        escape_x = 700 + min(st, 200) * 0.6
        game.characters.draw_person(screen, escape_x, ground, "thief", game.tick, 0, 1.5)
        game.characters.draw_person(screen, 300, ground, "police", game.tick, 0, 1.5,
                    game.selected_player, running=False, angle=10)
        game.widgets.speech_bubble(screen, (escape_x + 70, 250), "Até mais!", (escape_x + 70, 330),
                      fonts.body, 300, pop=ease_out((st - 16) / 12))
        for i in range(3):
            a = game.tick * .12 + i * math.tau / 3
            draw_star(screen, 300 + 62 + math.cos(a) * 34, ground - 225 + math.sin(a) * 8, 8, MUTED, OUTLINE)
    # painel de pontuação e desempenho
    panel(screen, (278, 542, 724, 88), (12, 22, 40, 232), 20, GOLD if win else MUTED, 2)
    shown = int(game.stats.score * min(1.0, st / 40))
    text(screen, "PONTUAÇÃO", fonts.tiny, MUTED, (304, 558))
    text(screen, f"{shown}/{MAX_SCORE}", fonts.heading, GOLD, (304, 576), shadow=True)
    text(screen, f"ACERTOS  {game.stats.correct_answers}/10", fonts.small, WHITE, (466, 554))
    text(screen, f"PRECISÃO  {game.stats.accuracy():.0f}%", fonts.small, CYAN, (466, 582))
    text(screen, f"DESVIOS  {game.stats.obstacles_avoided}", fonts.small, WHITE, (650, 554))
    text(screen, f"COLISÕES  {game.stats.collisions}", fonts.small, MUTED, (650, 582))
    stars = 0 if not win else (1 if game.stats.score < 60 else 2 if game.stats.score < MAX_SCORE else 3)
    for i in range(3):
        filled = i < stars and st > 40 + i * 12
        draw_star(screen, 864 + i * 42, 584, 17, GOLD if filled else (46, 62, 86), OUTLINE if filled else (86, 104, 130))
    # botoes
    game.result_buttons = []
    specs = (("JOGAR DE NOVO", "R", "restart", LIME),
             ("PERSONAGEM", "C", "character", PURPLE),
             ("MENU", "ENTER", "home", CYAN))
    for i, (label, key, action, color) in enumerate(specs):
        r = pygame.Rect(164 + i * 324, 642, 304, 48)
        hov = r.collidepoint(mouse_pos())
        panel(screen, r.move(0, -3 if hov else 0), (*mix((24, 40, 62), color, .35 if hov else .15), 240), 27, color, 3, shadow=True)
        label_font = fonts.small if label == "JOGAR DE NOVO" else fonts.button
        text(screen, label, label_font, WHITE, (r.centerx - 28, r.centery - 3 if hov else r.centery), True, shadow=True)
        game.widgets.keycap(screen, key, (r.right - 48, r.centery - (3 if hov else 0)), fonts.tiny, 30 if key != "ENTER" else 54)
        game.result_buttons.append((r, action))
