# Locked In: Debug Protocol

A 2D educational adventure game built with **Pygame**. Navigate through 10 rooms, answer Python programming questions at each terminal, and help Ktri escape NOVA's broken system.

## How to Run

```Shell
cd Code
python main.py
```

Requires **Pygame** (`pip install pygame` or `pygame-ce`).

## How to Play

| Key                 | Action                                       |
| ------------------- | -------------------------------------------- |
| `WASD` / Arrow Keys | Move Ktri around the room                    |
| `E`                 | Interact with the NOVA terminal (when close) |
| `N`                 | Move to the next room (after clearing)       |
| Mouse               | Click buttons and quiz answers               |

- **10 rooms**, each covers a Python topic (basics → OOP → algorithms)
- **2 questions per room** — get 3 wrong and you're sent back
- **Timer per quiz** — answer before time runs out
- **Score 16/20** to unlock the good ending

---

## Architecture (OOP Design)

| Module              | Job                                                                                        |
| ------------------- | ------------------------------------------------------------------------------------------ |
| `main.py`           | Entry point — just `Game().run()`                                                          |
| `game/engine.py`    | Main loop, loads assets, dispatches to active scene                                        |
| `game/scenes.py`    | 7 scene classes — each is one screen (Title, Game, Quiz, Ending, History, Settings, Pause) |
| `game/state.py`     | Single `GameState` object holding all mutable data (score, room, timer...)                 |
| `game/entities.py`  | `Player` (movement + animation) and `Particle` (confetti)                                  |
| `game/data.py`      | Quiz questions per room, room names                                                        |
| `game/managers.py`  | `SoundManager` (SFX/music) and `HistoryManager` (JSON persistence)                         |
| `game/constants.py` | Screen size, color palette                                                                 |

### Core Pattern

All scenes inherit from `BaseScene`, which defines 3 methods:

```Python
class BaseScene:
    def handle_event(self, event): pass  # Keyboard/mouse input
    def update(self): pass               # Per-frame logic
    def draw(self, surface): pass        # Rendering
```

The game loop calls them polymorphically — no if-chains:

```Python
self.scenes[self.state.scene].handle_event(event)
self.scenes[self.state.scene].update()
self.scenes[self.state.scene].draw(self.screen)
```

Switching screens is just `self.game.state.scene = "name"`.

### OOP Concepts Used

- **Inheritance** — 7 scenes from one base class
- **Polymorphism** — game loop treats all scenes identically
- **Composition** — `Game` owns state, player, sound, all scenes
- **Encapsulation** — `SoundManager.play_sfx("click")` hides mixer internals
- **Single Responsibility** — each file has exactly one concern
