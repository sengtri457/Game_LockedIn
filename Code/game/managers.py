import json
import os
from datetime import datetime

import pygame

from .constants import HISTORY_FILE, resource_path


class SoundManager:
    def __init__(self):
        self.sounds = {}
        self.current_track = None
        self.muted = False

    def load(self):
        sound_files = {
            "click": resource_path("sound/sfx_click.wav"),
            "correct": resource_path("sound/sfx_correct.mp3"),
            "wrong": resource_path("sound/sfx_wrong.mp3"),
            "interact": resource_path("sound/sfx_interact.mp3"),
            "clear": resource_path("sound/sfx_clear.mp3"),
        }
        for name, path in sound_files.items():
            try:
                if os.path.exists(path):
                    self.sounds[name] = pygame.mixer.Sound(path)
            except Exception as e:
                print(f"Error loading sound {path}: {e}")

    def play_sfx(self, name):
        if self.muted:
            return
        if name in self.sounds:
            self.sounds[name].play()

    def play_music(self, filename, loops=-1):
        if self.muted:
            return
        if self.current_track == filename:
            return
        try:
            path = resource_path(f"sound/{filename}")
            if os.path.exists(path):
                pygame.mixer.music.stop()
                pygame.mixer.music.load(path)
                pygame.mixer.music.play(loops)
                self.current_track = filename
        except Exception as e:
            print(f"Error playing music {filename}: {e}")


class HistoryManager:
    @staticmethod
    def load():
        if not os.path.exists(HISTORY_FILE):
            return []
        try:
            with open(HISTORY_FILE, "r") as f:
                return json.load(f)
        except Exception:
            return []

    @staticmethod
    def save(score, rooms_cleared):
        history = HistoryManager.load()
        new_entry = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "score": score,
            "rooms": rooms_cleared,
        }
        history.append(new_entry)
        history = history[-10:]
        try:
            with open(HISTORY_FILE, "w") as f:
                json.dump(history, f, indent=4)
        except Exception as e:
            print(f"Error saving history: {e}")
