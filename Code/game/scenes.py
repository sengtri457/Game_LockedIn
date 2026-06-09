import math
import random
import sys

import pygame

from .constants import *
from .data import room_name, pick_questions_for_room, get_label_for_letter
from .entities import Particle
from .managers import HistoryManager


def draw_text(surface, text, font, color, x, y, center=False):
    surf = font.render(text, True, color)
    rect = surf.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(surf, rect)


def draw_button(surface, text, x, y, w, h, color, hover_color, font):
    mouse = pygame.mouse.get_pos()
    rect = pygame.Rect(x, y, w, h)
    active = rect.collidepoint(mouse)
    pygame.draw.rect(surface, hover_color if active else color, rect, border_radius=8)
    pygame.draw.rect(surface, WHITE, rect, 2, border_radius=8)
    draw_text(surface, text, font, WHITE, x + w // 2, y + h // 2, center=True)
    return rect


class BaseScene:
    def __init__(self, game):
        self.game = game

    def handle_event(self, event):
        pass

    def update(self):
        pass

    def draw(self, surface):
        pass


class TitleScene(BaseScene):
    def __init__(self, game):
        super().__init__(game)
        self.start_btn = None
        self.hist_btn = None
        self.sett_btn = None
        self.quit_btn = None

    def draw(self, surface):
        g = self.game
        state = g.state

        if g.bg_images and state.bg_index < len(g.bg_images):
            surface.blit(g.bg_images[state.bg_index], (0, 0))
        elif g.title_bg:
            surface.blit(g.title_bg, (0, 0))
        else:
            surface.fill(DARK_BLUE)

        history = HistoryManager.load()
        if history:
            last = history[-1]
            pygame.draw.rect(surface, DARK_GREY, (20, 20, 260, 80), border_radius=8)
            pygame.draw.rect(surface, LIGHT_BLUE, (20, 20, 260, 80), 2, border_radius=8)
            draw_text(surface, "LAST GAME RECORD:", g.font_small, YELLOW, 30, 30)
            draw_text(surface, f"Date: {last['date']}", g.font_small, WHITE, 30, 50)
            draw_text(surface, f"Score: {last['score']} | Rooms: {last['rooms']}", g.font_small, GREEN, 30, 70)

        for i in range(0, SCREEN_H, 40):
            pygame.draw.line(surface, (20, 30, 60), (0, i), (SCREEN_W, i), 1)

        draw_text(surface, "LOCKED IN", g.font_large, LIGHT_BLUE, SCREEN_W // 2, 140, center=True)
        draw_text(surface, "DEBUG PROTOCOL", g.font_medium, GREEN, SCREEN_W // 2, 190, center=True)
        draw_text(surface, "Ktri is trapped. NOVA is broken. Escape using your CS knowledge.",
                  g.font_small, WHITE, SCREEN_W // 2, 240, center=True)

        self.start_btn = draw_button(surface, "START GAME", SCREEN_W // 2 - 100, 280, 200, 50, BLUE, GREEN, g.font_medium)
        self.hist_btn = draw_button(surface, "HISTORY", SCREEN_W // 2 - 100, 340, 200, 50, GREY, LIGHT_BLUE, g.font_medium)
        self.sett_btn = draw_button(surface, "SETTINGS", SCREEN_W // 2 - 100, 400, 200, 50, BLUE, YELLOW, g.font_medium)
        self.quit_btn = draw_button(surface, "QUIT", SCREEN_W // 2 - 100, 460, 200, 50, GREY, RED, g.font_medium)

        draw_text(surface, "Use WASD or Arrow Keys to move", g.font_small, GREY, SCREEN_W // 2, 540, center=True)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if self.start_btn and self.start_btn.collidepoint(pos):
                self.game.state.scene = "game"
            elif self.hist_btn and self.hist_btn.collidepoint(pos):
                self.game.state.scene = "history"
            elif self.sett_btn and self.sett_btn.collidepoint(pos):
                self.game.state.scene = "settings"
            elif self.quit_btn and self.quit_btn.collidepoint(pos):
                pygame.quit()
                sys.exit()


class GameScene(BaseScene):
    def __init__(self, game):
        super().__init__(game)
        self.keys = None
        self.key_rect = pygame.Rect(130, SCREEN_H // 2 - 15, 24, 24)

    def draw(self, surface):
        g = self.game
        state = g.state

        if state.current_room < len(g.room_bg_images):
            surface.blit(g.room_bg_images[state.current_room], (0, 0))
        else:
            surface.fill(DARK_GREY)
            for x in range(0, SCREEN_W, 60):
                for y in range(80, SCREEN_H, 60):
                    pygame.draw.rect(surface, (35, 35, 50), (x, y, 59, 59))
                    pygame.draw.rect(surface, (45, 45, 65), (x, y, 59, 59), 1)

        pygame.draw.rect(surface, DARK_BLUE, (0, 0, SCREEN_W, 70))
        draw_text(surface, f"Room {state.current_room + 1}/10:  {room_name(state.current_room)}",
                  g.font_medium, LIGHT_BLUE, 20, 20)
        draw_text(surface, f"Score: {state.score}", g.font_medium, GREEN, SCREEN_W - 160, 20)

        if state.difficulty != "easy":
            timer_color = RED if state.room_timer < 10 * 60 else YELLOW
            secs = max(0, state.room_timer // 60)
            draw_text(surface, f"TIME: {secs}s", g.font_medium, timer_color, SCREEN_W - 160, 45)

        if state.current_room not in state.rooms_cleared:
            if not state.has_key:
                pygame.draw.rect(surface, YELLOW, self.key_rect, border_radius=4)
                pygame.draw.rect(surface, WHITE, self.key_rect, 2, border_radius=4)
                draw_text(surface, "KEY", g.font_small, YELLOW, self.key_rect.centerx, self.key_rect.top - 12, center=True)

            if g.terminal_img:
                surface.blit(g.terminal_img, (g.terminal_rect.x, g.terminal_rect.y))
            else:
                pygame.draw.rect(surface, GREEN, g.terminal_rect, border_radius=6)
                pygame.draw.rect(surface, WHITE, g.terminal_rect, 2, border_radius=6)

            draw_text(surface, "NOVA", g.font_small, LIGHT_BLUE, g.terminal_rect.centerx, g.terminal_rect.centery - 10, center=True)
            draw_text(surface, "[E]", g.font_small, WHITE, g.terminal_rect.centerx, g.terminal_rect.centery + 10, center=True)

            if g.player.get_rect().colliderect(g.terminal_rect.inflate(30, 30)):
                if state.has_key:
                    draw_text(surface, "Press E to interact", g.font_small, YELLOW, SCREEN_W // 2, SCREEN_H - 40, center=True)
                else:
                    draw_text(surface, "Find the key first!", g.font_small, RED, SCREEN_W // 2, SCREEN_H - 40, center=True)
        else:
            pygame.draw.rect(surface, GREEN, g.terminal_rect, border_radius=6)
            draw_text(surface, "DONE", g.font_small, DARK_BLUE, g.terminal_rect.centerx, g.terminal_rect.centery, center=True)

            if state.current_room < 9:
                draw_text(surface, ">> Next Room: Press N", g.font_medium, YELLOW, SCREEN_W // 2, SCREEN_H - 40, center=True)
            else:
                draw_text(surface, ">> Press N to finish!", g.font_medium, GREEN, SCREEN_W // 2, SCREEN_H - 40, center=True)

        g.player.draw(surface)

    def update(self):
        self.keys = pygame.key.get_pressed()
        g = self.game
        state = g.state
        g.player.move(self.keys)

        if state.current_room not in state.rooms_cleared:
            if not state.has_key and g.player.get_rect().colliderect(self.key_rect):
                state.has_key = True
                g.sound.play_sfx("interact")

            if state.difficulty != "easy":
                if state.room_timer <= 0:
                    state.room_timer = state.room_max_time
                state.room_timer -= 1
                if state.room_timer <= 0:
                    state.room_timer = state.room_max_time
                    state.score = max(0, state.score - 2)
                    if state.score <= 0:
                        state.score = 0
                        state.particles = []
                        state.scene = "ending"

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            g = self.game
            state = g.state

            if event.key == pygame.K_e:
                if state.current_room not in state.rooms_cleared and state.has_key:
                    if g.player.get_rect().colliderect(g.terminal_rect.inflate(30, 30)):
                        g.sound.play_sfx("interact")
                        state.active_questions = pick_questions_for_room(state.current_room)
                        state.scene = "quiz"
                        state.q_index = 0
                        state.wrong_count = 0
                        state.hint_disabled = []
                        state.feedback = ""
                        if state.difficulty == "easy":
                            state.quiz_max_time = 999999
                        elif state.difficulty == "hard":
                            state.quiz_max_time = 10 * 60
                        else:
                            state.quiz_max_time = 20 * 60
                        state.quiz_timer = state.quiz_max_time

            if event.key == pygame.K_ESCAPE:
                self.game.state.scene = "pause"

            if event.key == pygame.K_n:
                if state.current_room in state.rooms_cleared:
                    if state.current_room < 9:
                        state.current_room += 1
                        state.has_key = False
                        state.room_timer = state.room_max_time
                        g.player.x = 100
                        g.player.y = SCREEN_H // 2 - 25
                    else:
                        state.scene = "ending"
                        state.particles = []


class QuizScene(BaseScene):
    def __init__(self, game):
        super().__init__(game)
        self.btn_rects = []

    def draw(self, surface):
        g = self.game
        state = g.state

        if g.quiz_bg:
            surface.blit(g.quiz_bg, (0, 0))
        else:
            surface.fill(DARK_BLUE)

        q_data = state.active_questions[state.q_index]
        total_q = len(state.active_questions)

        pygame.draw.rect(surface, BLACK, (0, 0, SCREEN_W, 80))
        draw_text(surface, "[ NOVA TERMINAL ]", g.font_medium, GREEN, SCREEN_W // 2, 20, center=True)

        secs = max(0, state.quiz_timer // 60)
        timer_color = RED if secs < 10 else YELLOW
        draw_text(surface, f"TIME: {secs}s", g.font_medium, timer_color, SCREEN_W - 120, 20)

        max_wrongs = {"easy": 4, "normal": 3, "hard": 1}.get(state.difficulty, 3)
        draw_text(surface, f"Question {state.q_index + 1} of {total_q}   |   Wrong: {state.wrong_count}/{max_wrongs}",
                  g.font_small, LIGHT_BLUE, SCREEN_W // 2, 50, center=True)

        pygame.draw.rect(surface, GREY, (40, 100, SCREEN_W - 80, 80), border_radius=8)
        pygame.draw.rect(surface, LIGHT_BLUE, (40, 100, SCREEN_W - 80, 80), 2, border_radius=8)
        draw_text(surface, q_data["question"], g.font_medium, WHITE, SCREEN_W // 2, 140, center=True)

        self.btn_rects = []
        for i, option in enumerate(q_data["options"]):
            if i in state.hint_disabled:
                continue
            bx = 80 if i % 2 == 0 else SCREEN_W // 2 + 20
            by = 220 + (i // 2) * 90
            btn = draw_button(surface, option, bx, by, 320, 60, BLUE, GREEN, g.font_small)
            self.btn_rects.append((btn, option[0]))

        if state.feedback == "correct":
            draw_text(surface, "CORRECT!  Module repaired.", g.font_medium, GREEN, SCREEN_W // 2, 430, center=True)
        elif state.feedback == "wrong":
            draw_text(surface, f"WRONG.  Answer was: {state.correct_answer_text}", g.font_medium, RED, SCREEN_W // 2, 430, center=True)

        draw_text(surface, "Click an answer  |  ESC=pause  |  H=hint (-1 score)", g.font_small, GREY, SCREEN_W // 2, SCREEN_H - 30, center=True)

    def update(self):
        state = self.game.state

        if state.feedback_timer > 0:
            state.feedback_timer -= 1
            if state.feedback_timer == 0:
                state.feedback = ""

        if state.difficulty != "easy":
            state.quiz_timer -= 1
            if state.quiz_timer <= 0:
                if state.current_room not in state.rooms_cleared:
                    state.rooms_cleared.append(state.current_room)
                    self.game.sound.play_sfx("clear")
                state.scene = "game"
                state.feedback = ""

    def handle_event(self, event):
        state = self.game.state

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if state.feedback != "":
                return

            for btn_rect, letter in self.btn_rects:
                if btn_rect.collidepoint(event.pos):
                    q_data = state.active_questions[state.q_index]
                    correct = q_data["answer"]

                    if letter == correct:
                        remaining = max(0, state.quiz_timer)
                        max_time = max(1, state.quiz_max_time)
                        bonus = min(2, int((remaining / max_time) * 2))
                        state.score += 1 + bonus
                        state.feedback = "correct"
                        state.feedback_timer = 40
                        self.game.sound.play_sfx("correct")

                        if state.q_index + 1 < len(state.active_questions):
                            pygame.time.wait(600)
                            state.q_index += 1
                            state.wrong_count = 0
                            state.hint_disabled = []
                            state.feedback = ""
                        else:
                            pygame.time.wait(600)
                            state.rooms_cleared.append(state.current_room)
                            self.game.sound.play_sfx("clear")
                            state.scene = "game"
                            state.feedback = ""
                    else:
                        state.correct_answer_text = get_label_for_letter(correct, q_data["options"])
                        state.wrong_count += 1
                        state.score -= 1
                        state.feedback = "wrong"
                        state.feedback_timer = 40
                        self.game.sound.play_sfx("wrong")

                        max_wrongs = {"easy": 4, "normal": 3, "hard": 1}.get(state.difficulty, 3)
                        if state.wrong_count >= max_wrongs:
                            state.wrong_count = 0
                            state.hint_disabled = []
                            pygame.time.wait(600)
                            if state.score <= 0:
                                state.score = 0
                                state.particles = []
                                state.scene = "ending"
                            elif state.q_index + 1 < len(state.active_questions):
                                state.q_index += 1
                            else:
                                state.rooms_cleared.append(state.current_room)
                                self.game.sound.play_sfx("clear")
                                state.scene = "game"
                            state.feedback = ""

                    return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.state.scene = "pause"
                return
            if event.key == pygame.K_h and state.feedback == "":
                q_data = state.active_questions[state.q_index]
                correct = q_data["answer"]
                wrong_indices = [i for i, opt in enumerate(q_data["options"])
                                 if not opt.startswith(correct + ".") and i not in state.hint_disabled]
                if wrong_indices and state.score > 0:
                    idx = random.choice(wrong_indices)
                    state.hint_disabled.append(idx)
                    state.score -= 1
                    if state.score <= 0:
                        state.score = 0
                        state.particles = []
                        state.scene = "ending"


class EndingScene(BaseScene):
    def __init__(self, game):
        super().__init__(game)
        self.menu_btn = None

    def draw(self, surface):
        g = self.game
        state = g.state
        surface.fill(DARK_BLUE)

        offset = (pygame.time.get_ticks() // 20) % 40
        for i in range(0, SCREEN_H + 40, 40):
            pygame.draw.line(surface, (20, 40, 20), (0, i - offset), (SCREEN_W, i - offset), 1)

        if state.score >= 16:
            color = GREEN
            title = "SYSTEM RESTORED"
        else:
            color = RED
            title = "SYSTEM FAILURE"

        for p in state.particles:
            p.draw(surface)

        pulse = abs(math.sin(pygame.time.get_ticks() * 0.005)) * 15
        draw_text(surface, title, g.font_large, color, SCREEN_W // 2, 150 - pulse, center=True)

        if state.score >= 16:
            draw_text(surface, "NOVA is back online. All doors unlocked.", g.font_medium, WHITE, SCREEN_W // 2, 220, center=True)
            draw_text(surface, "Ktri walks out just as the sun rises.", g.font_medium, LIGHT_BLUE, SCREEN_W // 2, 260, center=True)
            draw_text(surface, f"Final Score: {state.score} / 20", g.font_medium, YELLOW, SCREEN_W // 2, 320, center=True)
            draw_text(surface, '"Malicious file source: UNKNOWN. Investigation pending."',
                      g.font_small, GREEN, SCREEN_W // 2, 380, center=True)
        else:
            draw_text(surface, "NOVA shuts down. The alarm triggers.", g.font_medium, WHITE, SCREEN_W // 2, 220, center=True)
            draw_text(surface, "Security arrives. Ktri escapes, but NOVA is gone.",
                      g.font_medium, LIGHT_BLUE, SCREEN_W // 2, 260, center=True)
            draw_text(surface, f"Final Score: {state.score} / 20", g.font_medium, YELLOW, SCREEN_W // 2, 320, center=True)

        self.menu_btn = draw_button(surface, "Main Menu", SCREEN_W // 2 - 100, 450, 200, 50, BLUE, GREEN, g.font_medium)

    def update(self):
        state = self.game.state

        if not state.saved:
            HistoryManager.save(state.score, len(state.rooms_cleared))
            state.saved = True
            if state.score >= 16:
                self.game.sound.play_music("sfx_win.mp3", loops=0)
            else:
                self.game.sound.play_music("sfx_lose.mp3", loops=0)

        particle_color = GREEN if state.score >= 16 else RED
        if len(state.particles) < 150:
            import random
            state.particles.append(Particle(
                random.randint(0, SCREEN_W), random.randint(0, SCREEN_H), particle_color
            ))

        for p in state.particles[:]:
            p.update()
            if p.life <= 0:
                state.particles.remove(p)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.menu_btn and self.menu_btn.collidepoint(event.pos):
                state = self.game.state
                state.reset()
                self.game.player.x = 100
                self.game.player.y = SCREEN_H // 2 - 75


class HistoryScene(BaseScene):
    def __init__(self, game):
        super().__init__(game)
        self.back_btn = None

    def draw(self, surface):
        g = self.game
        surface.fill(DARK_BLUE)

        for i in range(0, SCREEN_H, 40):
            pygame.draw.line(surface, (20, 30, 60), (0, i), (SCREEN_W, i), 1)

        draw_text(surface, "GAME HISTORY", g.font_large, LIGHT_BLUE, SCREEN_W // 2, 60, center=True)
        draw_text(surface, "(Last 10 Games)", g.font_small, GREY, SCREEN_W // 2, 100, center=True)

        history = HistoryManager.load()

        if not history:
            draw_text(surface, "No history found yet. Play some games!",
                      g.font_medium, WHITE, SCREEN_W // 2, SCREEN_H // 2, center=True)
        else:
            start_y = 150
            for i, entry in enumerate(history):
                y_pos = start_y + i * 35
                date_str = entry.get("date", "N/A")
                score = entry.get("score", 0)
                rooms = entry.get("rooms", 0)

                bg_color = (40, 45, 70) if i % 2 == 0 else (30, 35, 55)
                pygame.draw.rect(surface, bg_color, (50, y_pos - 5, SCREEN_W - 100, 30), border_radius=5)

                draw_text(surface, f"{i + 1}.", g.font_small, YELLOW, 70, y_pos)
                draw_text(surface, date_str, g.font_small, WHITE, 120, y_pos)
                draw_text(surface, f"Score: {score}", g.font_small, GREEN, 350, y_pos)
                draw_text(surface, f"Rooms Cleared: {rooms}/10", g.font_small, LIGHT_BLUE, 500, y_pos)

        self.back_btn = draw_button(surface, "BACK TO MENU", SCREEN_W // 2 - 120, SCREEN_H - 80, 240, 50, BLUE, GREEN, g.font_medium)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_btn and self.back_btn.collidepoint(event.pos):
                self.game.state.scene = "title"


class SettingsScene(BaseScene):
    def __init__(self, game):
        super().__init__(game)
        self.back_btn = None
        self.bg_btns = []
        self.sound_btn = None
        self.diff_btns = []

    def draw(self, surface):
        g = self.game
        state = g.state
        surface.fill(DARK_BLUE)

        for i in range(0, SCREEN_H, 40):
            pygame.draw.line(surface, (20, 30, 60), (0, i), (SCREEN_W, i), 1)

        draw_text(surface, "SETTINGS", g.font_large, YELLOW, SCREEN_W // 2, 50, center=True)

        draw_text(surface, "Background", g.font_medium, WHITE, SCREEN_W // 2, 110, center=True)
        names = ["Classic", "Terminal", "Hallway", "Server Room"]
        self.bg_btns = []
        for i in range(len(g.bg_images)):
            bx = 80 if i % 2 == 0 else SCREEN_W // 2 + 20
            by = 140 + (i // 2) * 55
            color = GREEN if state.bg_index == i else BLUE
            btn = draw_button(surface, names[i], bx, by, 300, 45, color, LIGHT_BLUE, g.font_small)
            self.bg_btns.append((btn, i))

        sound_label = "SOUND: ON" if not g.sound.muted else "SOUND: OFF"
        sound_color = GREEN if not g.sound.muted else RED
        self.sound_btn = draw_button(surface, sound_label, SCREEN_W // 2 - 100, 280, 200, 45, sound_color, LIGHT_BLUE, g.font_medium)

        draw_text(surface, "Difficulty", g.font_medium, WHITE, SCREEN_W // 2, 360, center=True)
        diffs = [("EASY", "easy"), ("NORMAL", "normal"), ("HARD", "hard")]
        self.diff_btns = []
        for i, (label, value) in enumerate(diffs):
            bx = 80 + i * 230
            color = GREEN if state.difficulty == value else BLUE
            btn = draw_button(surface, label, bx, 390, 200, 45, color, LIGHT_BLUE, g.font_medium)
            self.diff_btns.append((btn, value))

        self.back_btn = draw_button(surface, "BACK", SCREEN_W // 2 - 100, SCREEN_H - 80, 200, 50, GREY, RED, g.font_medium)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            g = self.game
            for btn, idx in self.bg_btns:
                if btn.collidepoint(pos):
                    g.state.bg_index = idx
                    return
            if self.sound_btn and self.sound_btn.collidepoint(pos):
                g.sound.muted = not g.sound.muted
                return
            for btn, value in self.diff_btns:
                if btn.collidepoint(pos):
                    g.state.difficulty = value
                    return
            if self.back_btn and self.back_btn.collidepoint(pos):
                g.state.scene = "title"


class PauseScene(BaseScene):
    def __init__(self, game):
        super().__init__(game)
        self.resume_btn = None
        self.quit_btn = None

    def draw(self, surface):
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        draw_text(surface, "PAUSED", self.game.font_large, WHITE, SCREEN_W // 2, 200, center=True)

        self.resume_btn = draw_button(surface, "RESUME", SCREEN_W // 2 - 100, 300, 200, 50, BLUE, GREEN, self.game.font_medium)
        self.quit_btn = draw_button(surface, "QUIT TO MENU", SCREEN_W // 2 - 100, 370, 200, 50, GREY, RED, self.game.font_medium)

        draw_text(surface, "Press ESC to resume", self.game.font_small, GREY, SCREEN_W // 2, 460, center=True)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.state.scene = "game"
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.resume_btn and self.resume_btn.collidepoint(event.pos):
                self.game.state.scene = "game"
            elif self.quit_btn and self.quit_btn.collidepoint(event.pos):
                self.game.state.reset()
                self.game.player.x = 100
                self.game.player.y = SCREEN_H // 2 - 75
                self.game.state.scene = "title"
