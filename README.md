# Locked In: Debug Protocol

A 2D educational adventure game built with **Pygame**. Navigate through 10 rooms, answer Python programming questions at each terminal, and help Alex escape NOVA's broken system.

## How to Run

```Shell
cd Code
python main.py
```

Requires **Pygame** (`pip install pygame` or `pygame-ce`).

## How to Play

| Key                 | Action                                       |
| ------------------- | -------------------------------------------- |
| `WASD` / Arrow Keys | Move Alex around the room                    |
| `E`                 | Interact with the NOVA terminal (when close) |
| `N`                 | Move to the next room (after clearing)       |
| Mouse               | Click buttons and quiz answers               |

* **10 rooms**, each covers a Python topic (basics → OOP → algorithms)
* **2 questions per room** — get 3 wrong and you're sent back
* **Timer per quiz** — answer before time runs out
* **Score 16/20** to unlock the good ending

***

## Project Architecture (OOP Design)

The original monolithic script was refactored into a **modular package** using object-oriented principles for clean, reusable code.

### Package Structure

```
Code/
├── main.py                  # Entry point (7 lines)
├── game_history.json        # Saved game records
├── images/                  # 17 image assets
├── sound/                   # 10 audio files
└── game/                    # Core package
    ├── constants.py         # Screen size, colors
    ├── state.py             # GameState — single source of truth
    ├── data.py              # Quiz questions, room names
    ├── managers.py          # SoundManager, HistoryManager
    ├── entities.py          # Player, Particle
    ├── scenes.py            # 6 scene classes
    └── engine.py            # Game — main loop & resource loader
```

### Key OOP Concepts Used

#### 1. Encapsulation — Each class owns its data

* **`SoundManager`** — wraps all audio logic. Call `play_sfx("click")` without touching mixer internals.
* **`HistoryManager`** — handles JSON read/write. Static methods so any scene can log games.
* **`Player`** — receives its animation frames via constructor `Player(frames)`. No globals.

#### 2. Inheritance — Shared interface via base class

All scenes extend **`BaseScene`**:

```Python
class BaseScene:
    def handle_event(self, event): pass  # Keyboard/mouse input
    def update(self): pass               # Per-frame logic (timers, particles)
    def draw(self, surface): pass        # Rendering
```

This makes adding a new scene trivial — just subclass `BaseScene` and implement the three methods.

#### 3. Polymorphism — The game loop treats all scenes alike

```Python
# engine.py
self.scenes = {
    "title":    TitleScene(self),
    "game":     GameScene(self),
    "quiz":     QuizScene(self),
    "ending":   EndingScene(self),
    "history":  HistoryScene(self),
    "settings": SettingsScene(self),
}

# In the main loop — same interface, different behavior:
self.scenes[self.state.scene].handle_event(event)
self.scenes[self.state.scene].update()
self.scenes[self.state.scene].draw(self.screen)
```

Switching scenes is just `self.game.state.scene = "quiz"`.

#### 4. Composition — Game owns everything

The **`Game`** class holds the screen, clock, state, sound manager, player, resources, and all scenes. Every scene gets a reference to `game` and accesses what it needs through `self.game.*`.

#### 5. Single Responsibility

| Module         | Responsibility                         |
| -------------- | -------------------------------------- |
| `constants.py` | Configuration values                   |
| `state.py`     | Mutable game state + reset()           |
| `data.py`      | Static question data                   |
| `managers.py`  | Side-effect handling (audio, file I/O) |
| `entities.py`  | Game objects (Player, Particle)        |
| `scenes.py`    | Per-screen rendering and input         |
| `engine.py`    | Main loop orchestration                |

### Adding a New Feature (Example: a Pause Scene)

1. Create a `PauseScene(BaseScene)` in `scenes.py` with `handle_event`/`update`/`draw`
2. Register it in `engine.py`'s scene dict: `"pause": PauseScene(self)`
3. Switch to it with `self.game.state.scene = "pause"`

No changes needed to the game loop — polymorphism handles the rest.
