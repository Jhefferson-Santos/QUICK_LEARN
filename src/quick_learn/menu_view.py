"""Desenha os menus e as telas de preparação, pausa e aprendizado."""

import pygame

from .display import dim
from .drawing import darken, draw_glow, draw_star, lighten, mix, panel, text, title_text
from .game_config import DIFF_INFO, DIFFICULTIES, LANG_STYLE, LANGUAGES, MAP_LABEL, PLAYER_OPTIONS
from .match_view import draw_runner
from .scene import GROUND_Y, draw_bg, level_thumb
from .study_content import STUDY
from .visual_config import CYAN, GOLD, GREEN, INK, MUTED, OUTLINE, RED, W, WHITE
from .widgets import draw_icon, fit_font, mouse_pos


HOME_POLICE_X = 80


def _draw_backdrop(game):
    screen = game.display.screen
    draw_bg(screen, "Dificil", game.tick * 1.6, game.tick)
    dim(screen, 70)


def _draw_chasers(game, *, police_x=24):
    screen = game.display.screen
    game.characters.draw_person(screen, police_x, GROUND_Y + 6, "police", game.tick, 0, 1.25)
    game.characters.draw_person(screen, 1060, GROUND_Y + 6, "thief", game.tick + 7, 0, 1.25)


def draw_home(game):
    screen = game.display.screen
    fonts = game.fonts
    _draw_backdrop(game)
    _draw_chasers(game, police_x=HOME_POLICE_X)
    panel(screen, (190, 34, 900, 214), (10, 20, 38, 222), 30, CYAN, 3)
    draw_glow(screen, (640, 110), 200, CYAN, .5)
    title_text(screen, "QUICK LEARN", fonts.giant, WHITE, (640, 108), thick=4)
    text(screen, "Bem-vindo ao QUICK LEARN! Selecione a opção desejada.", fonts.bold, CYAN, (640, 190), True, shadow=True)
    text(screen, "Aprenda programação e teste o que sabe em uma perseguição policial.", fonts.small, MUTED, (640, 224), True)
    cards = []
    specs = [
        (pygame.Rect(250, 290, 370, 190), "TESTAR CONHECIMENTO", "Escolha linguagem e nível\ne responda no jogo", "quiz", CYAN, "test_language", "1"),
        (pygame.Rect(660, 290, 370, 190), "APRENDER", "Estude por módulos\ncom exemplos e exercícios", "book", GREEN, "learn_language", "2"),
    ]
    for rect, title, subtitle, icon, color, state, key in specs:
        hov = rect.collidepoint(mouse_pos())
        r = rect.move(0, -6 if hov else 0)
        if hov:
            draw_glow(screen, r.center, 240, color, .5)
        panel(screen, r, (*mix((18, 38, 58), color, .3 if hov else .12), 244), 26, color, 4 if hov else 3)
        pygame.draw.circle(screen, mix((10, 20, 36), color, .35), (r.x + 76, r.y + 94), 42)
        pygame.draw.circle(screen, color, (r.x + 76, r.y + 94), 42, 3)
        draw_icon(screen, icon, (r.x + 76, r.y + 94), 52, color)
        text(screen, title, fonts.bold, WHITE, (r.centerx, r.y + 30), True, shadow=True)
        for i, line in enumerate(subtitle.split("\n")):
            text(screen, line, fonts.small, MUTED, (r.x + 138, r.y + 72 + i * 24))
        game.widgets.pill(screen, (r.x + 28, r.bottom - 52, r.w - 56, 34), "      JOGAR" if state == "test_language" else "      ESTUDAR", darken(color, .3) if not hov else color, fonts.small,
             WHITE if not hov else INK)
        game.widgets.keycap(screen, key, (r.centerx - 50, r.bottom - 35), fonts.tiny, 26)
        cards.append((rect, state))
    # linguagens disponiveis
    for i, lang in enumerate(LANGUAGES):
        x = 330 + i * 124
        game.widgets.draw_lang_badge(screen, lang, (x + 17, 522), 32)
        text(screen, lang, fonts.small, WHITE, (x + 40, 512), shadow=True)
    return cards


def draw_choice_screen(game, heading, subtitle, options):
    screen = game.display.screen
    fonts = game.fonts
    _draw_backdrop(game)
    _draw_chasers(game)
    panel(screen, (250, 30, 780, 150), (10, 20, 38, 225), 26, CYAN, 2)
    heading_font = fit_font(heading, 710, 52, 26, True)
    title_text(screen, heading, heading_font, WHITE, (640, 84), thick=3)
    text(screen, subtitle, fonts.body, MUTED, (640, 142), True, shadow=True)
    buttons = []
    if options and options[0] in LANG_STYLE:
        for i, option in enumerate(options):
            rect = pygame.Rect(88 + i * 225, 240, 205, 250)
            hov = rect.collidepoint(mouse_pos())
            color = LANG_STYLE[option][0]
            r = rect.move(0, -8 if hov else 0)
            if hov:
                draw_glow(screen, r.center, 190, lighten(color, .2), .55)
            panel(screen, r, (*mix((18, 36, 56), color, .35 if hov else .14), 244), 22, lighten(color, .3) if hov else color, 4 if hov else 3)
            game.widgets.draw_lang_badge(screen, option, (r.centerx, r.y + 80), 92, hov)
            text(screen, option.upper(), fonts.bold, WHITE, (r.centerx, r.y + 158), True, shadow=True)
            text(screen, LANG_STYLE[option][2], fonts.tiny, MUTED, (r.centerx, r.y + 190), True)
            game.widgets.keycap(screen, str(i + 1), (r.centerx, r.bottom - 24), fonts.tiny, 28)
            buttons.append((rect, option))
    else:
        for i, option in enumerate(options):
            info = DIFF_INFO[option]
            rect = pygame.Rect(145 + i * 330, 215, 300, 330)
            hov = rect.collidepoint(mouse_pos())
            r = rect.move(0, -8 if hov else 0)
            if hov:
                draw_glow(screen, r.center, 230, info["color"], .5)
            panel(screen, r, (*mix((18, 36, 56), info["color"], .3 if hov else .1), 244), 24, info["color"], 4 if hov else 3)
            screen.blit(level_thumb(option), (r.x + 12, r.y + 12))
            text(screen, MAP_LABEL[option], fonts.tiny, WHITE, (r.x + 24, r.y + 20), shadow=True)
            text(screen, info["label"], fonts.heading, WHITE, (r.centerx, r.y + 198), True, shadow=True)
            for s in range(3):
                draw_star(screen, r.centerx - 30 + s * 30, r.y + 238, 11, GOLD if s < info["stars"] else (46, 62, 86), OUTLINE if s < info["stars"] else (86, 104, 130))
            for j, line in enumerate(info["desc"].split("\n")):
                text(screen, line, fonts.small, MUTED, (r.centerx, r.y + 268 + j * 22), True)
            game.widgets.keycap(screen, str(i + 1), (r.right - 34, r.y + 28), fonts.tiny, 28)
            buttons.append((rect, option))
    back = game.widgets.back_button(screen)
    return buttons, back


def draw_character_select(game):
    """Tela de escolha do heroi que participa de toda a partida."""
    screen = game.display.screen
    fonts = game.fonts
    _draw_backdrop(game)
    panel(screen, (175, 24, 930, 116), (10, 20, 38, 232), 26, CYAN, 3)
    heading_font = fit_font("ESCOLHA SEU PERSONAGEM", 850, 50, 28, True)
    title_text(screen, "ESCOLHA SEU PERSONAGEM", heading_font, WHITE, (640, 66), thick=3)
    text(screen, f"{game.selected_language}  ·  {DIFF_INFO[game.pending_difficulty]['label']}",
         fonts.body, MUTED, (640, 112), True, shadow=True)

    buttons = []
    card_w, card_h = 270, 216
    gap_x = 18
    for i, (sprite_key, label, color) in enumerate(PLAYER_OPTIONS):
        row = 0 if i < 4 else 1
        col = i if row == 0 else i - 4
        row_count = 4 if row == 0 else 3
        row_width = row_count * card_w + (row_count - 1) * gap_x
        start_x = (W - row_width) // 2
        rect = pygame.Rect(start_x + col * (card_w + gap_x), 164 + row * 238, card_w, card_h)
        hov = rect.collidepoint(mouse_pos())
        r = rect.move(0, -6 if hov else 0)
        if hov:
            draw_glow(screen, r.center, 180, color, .48)
        panel(screen, r, (*mix((16, 31, 50), color, .30 if hov else .13), 246),
              22, lighten(color, .25) if hov else color, 4 if hov else 3)
        pygame.draw.circle(screen, mix((16, 28, 44), color, .25), (r.centerx, r.y + 85), 72)
        game.characters.draw_person(screen, r.centerx - int(42 * .85), r.y + 153, "police",
                    game.tick + i * 3, 0, .85, sprite_key, running=hov)
        text(screen, label, fonts.bold, WHITE, (r.centerx, r.y + 166), True, shadow=True)
        game.widgets.pill(screen, (r.x + 44, r.bottom - 34, r.w - 88, 25), "SELECIONAR", darken(color, .35), fonts.tiny)
        game.widgets.keycap(screen, str(i + 1), (r.right - 26, r.y + 25), fonts.tiny, 26)
        buttons.append((rect, sprite_key))

    back = game.widgets.back_button(screen)
    return buttons, back


def draw_briefing(game):
    """Resumo da missão e dos controles antes de iniciar a partida."""
    screen = game.display.screen
    fonts = game.fonts
    _draw_backdrop(game)
    dim(screen, 60)
    panel(screen, (150, 24, 980, 660), (8, 17, 33, 238), 30, CYAN, 3)
    title_text(screen, "OPERAÇÃO CAPTURA", fonts.title, WHITE, (640, 68), thick=3)
    text(screen, "MISSÃO PREPARADA", fonts.small, CYAN, (640, 108), True, shadow=True)

    game.characters.draw_person(screen, 165, 550, "police", game.tick, 0, 1.45,
                game.selected_player, running=not game.reduced_motion)
    game.widgets.draw_name_tag(screen, 165 + int(42 * 1.45), 566, game.player_label(), CYAN)
    game.characters.draw_person(screen, 1000, 550, "thief", game.tick + 8, 0, 1.35,
                running=not game.reduced_motion)
    game.widgets.draw_name_tag(screen, 1000 + int(42 * 1.35), 566, "ALVO", RED)

    info = pygame.Rect(360, 132, 560, 408)
    panel(screen, info, (18, 34, 55, 238), 22, (74, 103, 138), 2)
    game.widgets.draw_lang_badge(screen, game.selected_language, (404, 176), 48)
    text(screen, game.selected_language.upper(), fonts.heading, WHITE, (444, 151), shadow=True)
    game.widgets.pill(screen, (744, 153, 142, 28), DIFF_INFO[game.difficulty]["label"],
         DIFF_INFO[game.difficulty]["color"], fonts.small, INK)

    text(screen, "OBJETIVO", fonts.small, GOLD, (392, 216), shadow=True)
    text(screen, "Responda 10 perguntas e alcance 50 de 70 pontos.", fonts.small, WHITE, (392, 244))
    text(screen, "Perguntas 3, 6 e 9 concedem bônus de consulta.", fonts.small, MUTED, (392, 270))

    text(screen, "CONTROLES", fonts.small, GOLD, (392, 310), shadow=True)
    controls = [
        ("ESPAÇO / ↑", "pular obstáculos"),
        ("1 / 2 / 3", "responder às alternativas"),
        ("L", "abrir biblioteca com 1 bônus"),
        ("P", "pausar ou continuar"),
        ("M", "ligar ou desligar o som"),
        ("F2", "reduzir animações"),
        ("F11", "alternar tela cheia"),
    ]
    for i, (key, label) in enumerate(controls):
        y = 342 + i * 26
        game.widgets.keycap(screen, key, (448, y + 10), fonts.tiny, 104)
        text(screen, label, fonts.tiny, WHITE, (514, y + 2))

    game.briefing_button = pygame.Rect(430, 592, 420, 58)
    hov = game.briefing_button.collidepoint(mouse_pos())
    panel(screen, game.briefing_button.move(0, -3 if hov else 0),
          (25, 92, 116, 245), 29, CYAN, 3)
    text(screen, "INICIAR MISSÃO", fonts.button, WHITE,
         (game.briefing_button.centerx - 24, game.briefing_button.centery - (3 if hov else 0)),
         True, shadow=True)
    game.widgets.keycap(screen, "ENTER", (game.briefing_button.right - 62,
                              game.briefing_button.centery - (3 if hov else 0)), fonts.tiny, 54)


def draw_pause(game):
    screen = game.display.screen
    fonts = game.fonts
    if game.pause_snapshot is not None:
        screen.blit(game.pause_snapshot, (0, 0))
    else:
        draw_runner(game)
    dim(screen, 185)
    panel(screen, (360, 180, 560, 360), (9, 18, 34, 246), 28, CYAN, 3)
    title_text(screen, "JOGO PAUSADO", fonts.title, WHITE, (640, 236), thick=3)
    text(screen, "Seu progresso está preservado.", fonts.body, MUTED, (640, 288), True)
    text(screen, f"Som: {'LIGADO' if game.sound.enabled else 'DESLIGADO'}", fonts.small,
         GREEN if game.sound.enabled else RED, (640, 330), True)
    text(screen, f"Movimento reduzido: {'SIM' if game.reduced_motion else 'NÃO'}", fonts.small,
         CYAN, (640, 360), True)
    text(screen, "P / ENTER / ESC para continuar", fonts.small, WHITE, (640, 408), True)
    text(screen, "M alterna o som  ·  F2 reduz efeitos  ·  F11 tela cheia",
         fonts.tiny, MUTED, (640, 438), True)
    game.pause_button = pygame.Rect(470, 468, 340, 52)
    panel(screen, game.pause_button, (24, 88, 111, 245), 26, CYAN, 3)
    text(screen, "CONTINUAR", fonts.button, WHITE, game.pause_button.center, True, shadow=True)


def draw_learning(game):
    screen = game.display.screen
    fonts = game.fonts
    _draw_backdrop(game)
    back = game.widgets.back_button(screen)
    game.back_rect = back
    game.widgets.draw_lang_badge(screen, game.study_language, (258, 45), 46)
    head = title_text(screen, "APRENDER", fonts.heading, WHITE, (390, 44), thick=2)
    text(screen, f"›  {game.study_language}", fonts.heading, CYAN, (head.right + 14, 26), shadow=True)
    panel(screen, (28, 92, 1224, 610), (12, 22, 40, 240), 24, CYAN, 3)
    game.study_index = max(0, min(game.study_index, len(STUDY[game.study_language]) - 1))
    return game.draw_lesson_view((54, 112, 1172, 570), game.study_language, game.study_index, "learn")


def draw_menu(game):
    buttons, _ = draw_choice_screen(game, "OPERAÇÃO CAPTURA", "Escolha o mapa", DIFFICULTIES)
    return buttons
