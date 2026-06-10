import os
import sys


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        internal = os.path.join(base_path, "_internal")
        if os.path.isdir(internal):
            top_dir = relative_path.split(os.sep)[0]
            test_path = os.path.join(internal, top_dir)
            if os.path.isdir(test_path):
                base_path = internal
    return os.path.join(base_path, relative_path)


SCREEN_W = 800
SCREEN_H = 600
HISTORY_FILE = resource_path("game_history.json")

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
DARK_BLUE = (15, 20, 40)
BLUE = (30, 80, 180)
LIGHT_BLUE = (100, 180, 255)
GREEN = (50, 200, 100)
RED = (200, 50, 50)
YELLOW = (255, 200, 50)
GREY = (60, 60, 80)
DARK_GREY = (30, 30, 45)
