"""Coordena a partida e o loop do runner educativo Quick Learn."""

import random
import sys

import pygame

from . import match_view, menu_view
from .audio import SoundBank
from .challenges import special_action_text, special_for_checkpoint
from .characters import CharacterRenderer
from .controls import handle_click, handle_key
from .display import GameDisplay
from .effects import Effects
from .game_config import (
    DIFFICULTIES,
    LANG_STYLE,
    LANGUAGES,
    OBSTACLE_SPAWN_FRAMES,
    OBSTACLES_BY_LEVEL,
    PLAYER_LABELS,
    RUNNER_SEGMENT_MS,
)
from .lesson_view import LessonView
from .match_stats import CAPTURE_GOAL, MatchStats
from .questions import build_match_questions
from .scene import GROUND_Y
from .sprites import load_run_cycles, load_sprites
from .study_content import STUDY
from .visual_config import RED, W
from .widgets import GameFonts, Widgets

FPS = 60
STUDY_SECONDS = 20
EFFECT_STATES = ("runner", "question", "action", "result")


class OperationCapture:
    def __init__(self):
        pygame.init()
        self.display = GameDisplay()
        self.clock = pygame.time.Clock()
        self.fonts = GameFonts()
        self.sound = SoundBank()
        self.characters = CharacterRenderer(load_sprites(), load_run_cycles())
        self.effects = Effects(self.fonts.heading)

        self.state = "home"
        self.selected_language = "Python"
        self.difficulty = "Facil"
        self.pending_difficulty = "Facil"
        self.selected_player = "police"
        self.stats = MatchStats()
        self.q_index = 0
        self.questions = []
        self.previous_question_order = []
        self.jiu_variant = "JIU-JITSU-M"
        self.current = None
        self.special_kind = None
        self.selected = None
        self.answered = False
        self.answer_correct = False
        self.feedback = ""
        self.feedback_until = 0
        self.action_until = 0
        self.action_start = 0
        self.action_duration = 1
        self.action_label = ""
        self.runner_scroll = 0.0
        self.speed = 6.0
        self.tick = 0
        self.jump_y = 0.0
        self.jump_v = 0.0
        self.obstacles = []
        self.spawn_timer = 0
        self.study_language = "Python"
        self.study_index = 0
        self.study_until = 0
        self.study_return_state = "question"
        self.study_cost_paid = False
        self.study_message = ""
        self.result_win = False
        self.result_reason = ""
        self.result_sound_played = False
        self.reduced_motion = False
        self.fullscreen = False
        self.pause_return_state = "runner"
        self.pause_started = 0
        self.pause_snapshot = None
        self.briefing_button = pygame.Rect(0, 0, 0, 0)
        self.pause_button = pygame.Rect(0, 0, 0, 0)
        # estado visual
        self.score_disp = 0.0
        self.heart_anim = {}
        self.land_squash = 1.0
        self.hit_flash = 0.0
        self.hit_obstacle = "CONE"
        self._impact_fired = False
        self.state_tick = 0
        self.last_state = None
        self.fade = 1.0
        self.study_tabs = []
        self.study_modules = []
        self.learn_modules_rects = []
        self.result_buttons = []
        self.back_rect = pygame.Rect(0, 0, 0, 0)
        self.widgets = Widgets(
            small=self.fonts.small,
            tiny=self.fonts.tiny,
            bold=self.fonts.bold,
            lang_style=LANG_STYLE,
        )
        self.lesson_view = LessonView(
            widgets=self.widgets,
            body_font=self.fonts.body,
            heading_font=self.fonts.heading,
            code_font=self.fonts.code,
        )

    def start(self, difficulty, language=None):
        self.difficulty = difficulty
        self.pending_difficulty = difficulty
        self.selected_language = language or self.selected_language
        self.questions, self.previous_question_order = build_match_questions(
            self.selected_language, self.previous_question_order,
        )
        self.stats = MatchStats()
        self.score_disp = 0.0
        self.result_sound_played = False
        self.q_index = 0
        self.speed = {"Facil": 6.0, "Medio": 7.2, "Dificil": 8.5}[difficulty]
        self.runner_scroll = 0
        self.jump_y = 0
        self.jump_v = 0
        self.obstacles = []
        self.spawn_timer = 0
        self.tick = 0
        self.heart_anim = {}
        self.land_squash = 1.0
        if hasattr(self, "runner_checkpoint"):
            del self.runner_checkpoint
        self.effects.particles.clear()
        self.effects.floaters.clear()
        self.effects.rings.clear()
        self.prepare_question()
        self.state = "briefing"

    def current_special(self):
        return special_for_checkpoint(self.q_index + 1, self.selected_player)

    def player_label(self):
        return PLAYER_LABELS.get(self.selected_player, "POLICIAL")

    def toggle_pause(self):
        now = pygame.time.get_ticks()
        if self.state == "paused":
            paused_for = now - self.pause_started
            if self.feedback_until:
                self.feedback_until += paused_for
            if self.action_until:
                self.action_until += paused_for
                self.action_start += paused_for
            if hasattr(self, "runner_checkpoint"):
                self.runner_checkpoint += paused_for
            if self.study_until and self.pause_return_state == "study":
                self.study_until += paused_for
            self.state = self.pause_return_state
            return
        if self.state not in ("runner", "question", "action", "study"):
            return
        self.pause_return_state = self.state
        self.pause_started = now
        self.pause_snapshot = self.display.screen.copy()
        self.state = "paused"

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        try:
            self.display.set_mode(fullscreen=self.fullscreen)
        except pygame.error:
            self.fullscreen = False
            self.display.set_mode(fullscreen=False)

    def prepare_question(self):
        if self.q_index >= 10:
            self.state = "result"
            self.result_win = self.stats.score >= CAPTURE_GOAL
            self.result_reason = "Você capturou o ladrão!" if self.result_win else "O ladrão conseguiu escapar."
            return
        self.state = "question"
        self.current = self.questions[self.q_index]
        self.selected = None
        self.answered = False
        self.answer_correct = False
        self.feedback = ""
        special = self.current_special()
        self.special_kind = special[0] if special else None

    def jump(self):
        if self.state == "runner" and self.jump_y == 0:
            self.jump_v = 18
            self.stats.jumps += 1
            self.sound.play("jump")
            self.effects.dust(175 + 40, GROUND_Y, 5)
            self.effects.ring(175 + 44, GROUND_Y - 4, (255, 255, 255), 46, 16)

    def begin_runner(self):
        """Inicia um trecho jogável longo o bastante para os obstáculos chegarem."""
        self.state = "runner"
        self.obstacles = [[random.choice(OBSTACLES_BY_LEVEL[self.difficulty]), W - 120]]
        self.spawn_timer = -30
        self.runner_scroll += 120
        self.runner_checkpoint = pygame.time.get_ticks() + RUNNER_SEGMENT_MS[self.difficulty]

    def answer(self, option):
        if self.state != "question" or self.answered:
            return
        self.selected = option
        self.answered = True
        correct = self.current[3]
        self.answer_correct = option == correct
        special = self.current_special()
        now = pygame.time.get_ticks()
        self._impact_fired = False
        self.stats.record_answer(correct=self.answer_correct, special=bool(special))
        if self.answer_correct:
            if special:
                self.feedback = "CORRETO! +1 bônus de consulta. Nenhum ponto foi alterado."
                self.action_label = special_action_text(self.selected_player, True, special)
                self.sound.play("bonus")
            else:
                self.feedback = "CORRETO! +10 pontos. Obstáculo superado!"
                self.action_label = "Boa! Você passou pelo obstáculo."
                self.sound.play("correct")
            self.action_duration = 4200 if special else 1200
        else:
            self.heart_anim[max(0, self.stats.lives)] = 34
            self.feedback = f"INCORRETO. Resposta correta: {self.current[2][correct]}."
            self.sound.play("wrong")
            self.hit_obstacle = random.choice(["CONE", "LIXEIRA", "BARREIRA", "CACHORRO"])
            if special:
                self.action_label = special_action_text(self.selected_player, False, special)
            else:
                self.action_label = "O obstáculo atingiu seu personagem! -1 vida."
            self.action_duration = 4600 if special else 1400
        # Mostra a seleção e o feedback dentro da pergunta antes de avançar.
        # Desafios especiais seguem depois para sua cena animada exclusiva.
        self.feedback_until = now + (2400 if special else 1900)

    def open_study(self):
        if self.state not in ("question", "runner"):
            return
        if not self.stats.spend_bonus():
            self.study_message = "Conquiste um bônus acertando um desafio especial."
            self.effects.pop_text("Sem bônus!", 640, 330, RED, self.fonts.bold, 50)
            return
        self.study_cost_paid = True
        self.study_until = pygame.time.get_ticks() + STUDY_SECONDS * 1000
        self.study_return_state = self.state
        self.study_language = self.current[0] if self.current else "Python"
        self.study_index = 0
        self.state = "study"

    def on_hit(self):
        """Efeitos visuais quando um obstaculo atinge o policial no trecho de corrida."""
        self.sound.play("hit")
        self.heart_anim[max(0, self.stats.lives)] = 34
        self.hit_flash = 1.0
        self.effects.kick(13)
        self.effects.flash_screen((255, 70, 70), .45)
        self.effects.stars(215, GROUND_Y - 90, 9)
        self.effects.pop_text("-1 VIDA", 230, GROUND_Y - 170, RED, self.fonts.heading)

    def end_by_lives(self):
        self.effects.particles = [p for p in self.effects.particles if p[9] != "paper"]
        self.state = "result"
        self.result_win = False
        self.result_reason = "Seu personagem ficou sem energia. O ladrão escapou."

    def update(self, dt):
        if self.state == "paused":
            return
        self.tick += 1
        self.state_tick += 1
        self.effects.update()
        self.score_disp += (self.stats.score - self.score_disp) * 0.18
        if abs(self.stats.score - self.score_disp) < .05:
            self.score_disp = float(self.stats.score)
        for k in list(self.heart_anim):
            self.heart_anim[k] -= 1
            if self.heart_anim[k] <= 0:
                del self.heart_anim[k]
        self.hit_flash = max(0.0, self.hit_flash - 0.06)
        self.land_squash += (1.0 - self.land_squash) * 0.25
        if self.state == "question":
            self.runner_scroll += self.speed * 0.55
            if self.answered and pygame.time.get_ticks() >= self.feedback_until:
                special = self.current_special()
                if special:
                    now = pygame.time.get_ticks()
                    self.action_start = now
                    self.action_until = now + self.action_duration
                    self.state = "action"
                elif self.stats.lives <= 0:
                    self.end_by_lives()
                else:
                    self.q_index += 1
                    if self.q_index >= 10:
                        self.state = "result"
                        self.result_win = self.stats.score >= CAPTURE_GOAL
                        self.result_reason = "Você capturou o ladrão!" if self.result_win else "O ladrão conseguiu escapar."
                    else:
                        self.begin_runner()
        if self.state == "runner":
            self.runner_scroll += self.speed
            self.speed = min(self.speed + 0.0015, 13.0)
            was_air = self.jump_y > 0
            if self.jump_y > 0 or self.jump_v > 0:
                self.jump_y += self.jump_v
                self.jump_v -= 0.85
                if self.jump_y <= 0:
                    self.jump_y = 0
                    self.jump_v = 0
            if was_air and self.jump_y == 0:
                self.land_squash = 0.82
                self.effects.dust(215, GROUND_Y, 6)
            if self.jump_y == 0 and self.tick % 5 == 0:
                self.effects.dust(165, GROUND_Y - 2, 1)
            self.spawn_timer += 1
            spawn_min, spawn_max = OBSTACLE_SPAWN_FRAMES[self.difficulty]
            if self.spawn_timer > random.randint(spawn_min, spawn_max):
                self.spawn_timer = 0
                kind = random.choice(OBSTACLES_BY_LEVEL[self.difficulty])
                self.obstacles.append([kind, W + 40])
            for obstacle in self.obstacles:
                obstacle[1] -= self.speed
            self.obstacles = [o for o in self.obstacles if o[1] > -150]
            # Colisao arcade: pular evita os obstaculos baixos; muro exige passar pelo checkpoint.
            for obstacle in self.obstacles[:]:
                ox = obstacle[1]
                if 175 < ox < 235:
                    safe_jump = self.jump_y > 62
                    if obstacle[0] == "MURO":
                        safe_jump = self.jump_y > 105
                    if not safe_jump:
                        self.stats.record_collision()
                        self.on_hit()
                        self.obstacles.remove(obstacle)
                        if self.stats.lives <= 0:
                            self.end_by_lives()
                        break
                    else:
                        self.stats.obstacles_avoided += 1
                        self.obstacles.remove(obstacle)
            if hasattr(self, "runner_checkpoint") and pygame.time.get_ticks() >= self.runner_checkpoint:
                del self.runner_checkpoint
                self.prepare_question()
            if self.q_index >= 10:
                self.state = "result"
                self.result_win = self.stats.score >= CAPTURE_GOAL
        elif self.state == "action":
            self.runner_scroll += self.speed * 0.15
            if pygame.time.get_ticks() >= self.action_until:
                if self.stats.lives <= 0:
                    self.end_by_lives()
                else:
                    self.q_index += 1
                    if self.q_index >= 10:
                        self.state = "result"
                        self.result_win = self.stats.score >= CAPTURE_GOAL
                        self.result_reason = "Você capturou o ladrão!" if self.result_win else "O ladrão conseguiu escapar."
                    else:
                        self.begin_runner()

    def draw_lesson_view(self, rect, language, index, hint="learn"):
        return self.lesson_view.draw(
            self.display.screen,
            rect,
            language,
            index,
            lessons=STUDY[language],
            style=LANG_STYLE[language],
            hint=hint,
        )

    def go_back(self):
        """Mesmo comportamento da tecla ESC. Retorna False quando deve sair do programa."""
        if self.state == "paused":
            self.toggle_pause()
        elif self.state == "briefing":
            self.state = "player_select"
        elif self.state == "study":
            self.state = self.study_return_state
        elif self.state == "learn_modules":
            self.state = "learn_language"
        elif self.state == "test_level":
            self.state = "test_language"
        elif self.state == "player_select":
            self.state = "test_level"
        elif self.state in ("test_language", "learn_language"):
            self.state = "home"
        elif self.state in ("question", "runner", "action", "result", "menu"):
            self.state = "home"
        else:
            return False
        return True

    def run(self):
        running = True
        buttons = []
        back = pygame.Rect(0, 0, 0, 0)
        module_buttons = []
        while running:
            dt = self.clock.tick(FPS) / 1000
            buttons = []
            try:
                if self.state == "home":
                    buttons = menu_view.draw_home(self)
                elif self.state == "test_language":
                    buttons, back = menu_view.draw_choice_screen(self, "TESTAR CONHECIMENTO", "Primeiro, escolha a linguagem", LANGUAGES)
                elif self.state == "test_level":
                    buttons, back = menu_view.draw_choice_screen(self, "ESCOLHA O NÍVEL", f"Linguagem selecionada: {self.selected_language}", DIFFICULTIES)
                elif self.state == "player_select":
                    buttons, back = menu_view.draw_character_select(self)
                elif self.state == "briefing":
                    menu_view.draw_briefing(self)
                elif self.state == "learn_language":
                    buttons, back = menu_view.draw_choice_screen(self, "QUAL LINGUAGEM VOCÊ DESEJA APRENDER?", "Escolha uma linguagem para estudar", LANGUAGES)
                elif self.state == "learn_modules":
                    module_buttons = menu_view.draw_learning(self)
                elif self.state == "menu":
                    buttons = menu_view.draw_menu(self)
                elif self.state == "runner":
                    match_view.draw_runner(self)
                elif self.state == "question":
                    match_view.draw_question(self)
                elif self.state == "action":
                    match_view.draw_action(self)
                elif self.state == "study":
                    if match_view.draw_study(self) <= 0:
                        self.state = self.study_return_state
                        self.study_message = "Tempo encerrado! Boa sorte na pergunta."
                elif self.state == "result":
                    if not self.result_sound_played:
                        self.sound.play("win" if self.result_win else "lose")
                        self.result_sound_played = True
                    match_view.draw_result(self)
                elif self.state == "paused":
                    menu_view.draw_pause(self)
                if self.state in EFFECT_STATES and not self.reduced_motion:
                    self.effects.draw(self.display.screen)
            except pygame.error as exc:  # nao derruba o jogo por falha de desenho isolada
                print("Aviso visual:", exc)

            self.update(dt)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if not handle_key(self, event.key):
                        running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    handle_click(self, event.pos, buttons, back, module_buttons)

            # transicao suave entre telas
            if self.state != self.last_state:
                self.last_state = self.state
                self.state_tick = 0
                self.fade = 1.0
            self.present()

        pygame.quit()
        sys.exit()

    def present(self):
        self.fade = self.display.present(
            self.effects,
            shake=self.state in EFFECT_STATES and not self.reduced_motion,
            flash=not self.reduced_motion,
            fade=self.fade,
        )


if __name__ == "__main__":
    OperationCapture().run()
