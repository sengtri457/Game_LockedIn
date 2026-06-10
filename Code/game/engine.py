import sys

import pygame

from .constants import SCREEN_H, SCREEN_W, resource_path


from .entities import Player
from .managers import SoundManager
from .scenes import (EndingScene, GameScene, HistoryScene, PauseScene,
                     QuizScene, SettingsScene, TitleScene)
from .state import GameState


class Game:
    def __init__(self):
        pygame.display.set_caption("Locked In: Debug Protocol")
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.FULLSCREEN)
        self.clock = pygame.time.Clock()
        self.state = GameState()
        self.sound = SoundManager()
        self.sound.load()
        self._load_images()
        self._init_fonts()
        self.player = Player(self.alex_frames)
        self.terminal_rect = pygame.Rect(SCREEN_W - 150, SCREEN_H // 2 - 70, 120, 140)

        self.scenes = {
            "title": TitleScene(self),
            "game": GameScene(self),
            "quiz": QuizScene(self),
            "ending": EndingScene(self),
            "history": HistoryScene(self),
            "settings": SettingsScene(self),
            "pause": PauseScene(self),
        }

    def _load_images(self):
        try:
            self.alex_frames = [
                pygame.transform.scale(
                    pygame.image.load(resource_path("images/Action1-01.png")).convert_alpha(), (120, 150)),
                pygame.transform.scale(
                    pygame.image.load(resource_path("images/Action2-01.png")).convert_alpha(), (120, 150)),
                pygame.transform.scale(
                    pygame.image.load(resource_path("images/Action3-01.png")).convert_alpha(), (120, 150)),
            ]

            self.title_bg = pygame.transform.scale(
                pygame.image.load(resource_path("images/windows_glowing_red_and_blue.jpg")).convert(), (SCREEN_W, SCREEN_H))

            bg_options = [
                resource_path("images/windows_glowing_red_and_blue.jpg"),
                resource_path("images/monospace_text_multiple.jpg"),
                resource_path("images/school_hallway.jpg"),
                resource_path("images/room5.jpg"),
            ]
            self.bg_images = [
                pygame.transform.scale(pygame.image.load(p).convert(), (SCREEN_W, SCREEN_H))
                for p in bg_options
            ]

            self.terminal_img = pygame.transform.scale(
                pygame.image.load(resource_path("images/a_computer_terminal_screen_glitchy_digital_effect.jpg")).convert(), (120, 140))
            self.quiz_bg = pygame.transform.scale(
                pygame.image.load(resource_path("images/monospace_text_multiple.jpg")).convert(), (SCREEN_W, SCREEN_H))

            room_filenames = [
                resource_path("images/school_hallway.jpg"), resource_path("images/room2.jpg"), resource_path("images/room3.jpg"),
                resource_path("images/room4.jpg"), resource_path("images/room5.jpg"), resource_path("images/room6.jpg"),
                resource_path("images/room7.jpg"), resource_path("images/room8.jpg"), resource_path("images/room9.jpg"), resource_path("images/room10.jpg"),
            ]
            self.room_bg_images = [
                pygame.transform.scale(pygame.image.load(f).convert(), (SCREEN_W, SCREEN_H))
                for f in room_filenames
            ]
        except pygame.error as e:
            print(f"Error loading images: {e}")
            self.alex_frames = []
            self.title_bg = self.terminal_img = self.quiz_bg = None
            self.bg_images = []
            self.room_bg_images = []

    def _init_fonts(self):
        self.font_large = pygame.font.SysFont("Courier New", 36, bold=True)
        self.font_medium = pygame.font.SysFont("Courier New", 24)
        self.font_small = pygame.font.SysFont("Courier New", 18)

    def run(self):
        while True:
            self.clock.tick(60)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.sound.play_sfx("click")
                self.scenes[self.state.scene].handle_event(event)

            self._handle_music()
            self.scenes[self.state.scene].update()
            self.scenes[self.state.scene].draw(self.screen)
            pygame.display.update()

    def _handle_music(self):
        music_map = {
            "title": "bgm_title.mp3",
            "game": "bgm_game.wav",
            "quiz": "bgm_quiz.wav",
        }
        if self.state.scene in music_map:
            self.sound.play_music(music_map[self.state.scene])
