"""Converte as entradas do teclado e do mouse em ações do jogo."""

import webbrowser

import pygame

from .game_config import DIFFICULTIES, LANGUAGES, PLAYER_OPTIONS
from .match_view import option_rect
from .study_content import STUDY


def handle_key(game, key):
    """Retorna False quando o jogador pede para fechar o jogo."""
    if key == pygame.K_ESCAPE:
        return game.go_back()
    elif key == pygame.K_F11:
        game.toggle_fullscreen()
    elif key == pygame.K_m:
        game.sound.toggle()
    elif key == pygame.K_F2:
        game.reduced_motion = not game.reduced_motion
        if game.reduced_motion:
            game.effects.particles.clear()
            game.effects.floaters.clear()
            game.effects.rings.clear()
            game.effects.flash = 0
    elif key == pygame.K_p:
        game.toggle_pause()
    elif game.state == "paused" and key in (pygame.K_RETURN, pygame.K_SPACE):
        game.toggle_pause()
    elif game.state == "briefing" and key == pygame.K_RETURN:
        game.state = "question"
        game.sound.play("start")
    elif key in (pygame.K_SPACE, pygame.K_UP):
        game.jump()
    elif key == pygame.K_l:
        game.open_study()
    elif game.state == "home" and key in (pygame.K_1, pygame.K_2):
        game.state = "test_language" if key == pygame.K_1 else "learn_language"
    elif game.state in ("test_language", "learn_language") and pygame.K_1 <= key <= pygame.K_5:
        value = LANGUAGES[key - pygame.K_1]
        if game.state == "test_language":
            game.selected_language = value
            game.state = "test_level"
        else:
            game.study_language = value
            game.study_index = 0
            game.state = "learn_modules"
    elif game.state == "test_level" and key in (pygame.K_1, pygame.K_2, pygame.K_3):
        game.pending_difficulty = DIFFICULTIES[key - pygame.K_1]
        game.state = "player_select"
    elif game.state == "player_select" and pygame.K_1 <= key <= pygame.K_7:
        game.selected_player = PLAYER_OPTIONS[key - pygame.K_1][0]
        game.start(game.pending_difficulty, game.selected_language)
    elif game.state == "question" and key in (pygame.K_1, pygame.K_2, pygame.K_3):
        game.answer(key - pygame.K_1)
    elif game.state == "learn_modules" and key == pygame.K_w:
        webbrowser.open(STUDY[game.study_language][game.study_index][4])
    elif game.state == "learn_modules" and key in (pygame.K_LEFT, pygame.K_RIGHT):
        game.study_index = max(0, min(len(STUDY[game.study_language]) - 1, game.study_index + (1 if key == pygame.K_RIGHT else -1)))
    elif game.state == "study":
        if key == pygame.K_RIGHT:
            game.study_index += 1
        elif key == pygame.K_LEFT:
            game.study_index -= 1
        elif key == pygame.K_w:
            lesson = STUDY[game.study_language][game.study_index]
            webbrowser.open(lesson[4])
        elif key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5):
            game.study_language = LANGUAGES[key - pygame.K_1]
            game.study_index = 0
    elif game.state == "result" and key == pygame.K_RETURN:
        game.state = "home"
    elif game.state == "result" and key == pygame.K_r:
        game.start(game.difficulty, game.selected_language)
    elif game.state == "result" and key == pygame.K_c:
        game.pending_difficulty = game.difficulty
        game.state = "player_select"
    return True


def handle_click(game, position, buttons, back, module_buttons):
    if game.state == "home":
        for rect, target in buttons:
            if rect.collidepoint(position):
                game.state = target
    elif game.state in ("test_language", "test_level", "learn_language"):
        if back.collidepoint(position):
            game.go_back()
        else:
            for rect, value in buttons:
                if rect.collidepoint(position):
                    if game.state == "test_language":
                        game.selected_language = value
                        game.state = "test_level"
                    elif game.state == "test_level":
                        game.pending_difficulty = value
                        game.state = "player_select"
                    elif game.state == "learn_language":
                        game.study_language = value
                        game.study_index = 0
                        game.state = "learn_modules"
                    break
    elif game.state == "player_select":
        if back.collidepoint(position):
            game.go_back()
        else:
            for rect, sprite_key in buttons:
                if rect.collidepoint(position):
                    game.selected_player = sprite_key
                    game.start(game.pending_difficulty, game.selected_language)
                    break
    elif game.state == "briefing" and game.briefing_button.collidepoint(position):
        game.state = "question"
        game.sound.play("start")
    elif game.state == "paused" and game.pause_button.collidepoint(position):
        game.toggle_pause()
    elif game.state == "learn_modules":
        if game.back_rect.collidepoint(position):
            game.go_back()
        for rect, index in module_buttons:
            if rect.collidepoint(position):
                game.study_index = index
    elif game.state == "menu":
        for rect, name in buttons:
            if rect.collidepoint(position):
                game.start(name, game.selected_language)
    elif game.state == "question":
        for i in range(3):
            if option_rect(i).collidepoint(position):
                game.answer(i)
    elif game.state == "study":
        for rect, lang in game.study_tabs:
            if rect.collidepoint(position):
                game.study_language = lang
                game.study_index = 0
        for rect, index in game.study_modules:
            if rect.collidepoint(position):
                game.study_index = index
    elif game.state == "result":
        for rect, action in game.result_buttons:
            if rect.collidepoint(position):
                if action == "restart":
                    game.start(game.difficulty, game.selected_language)
                elif action == "character":
                    game.pending_difficulty = game.difficulty
                    game.state = "player_select"
                else:
                    game.state = "home"
