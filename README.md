<div align="center">
  <h1>Pygame Arcade</h1>
  <p>Two local two-player games built with Python and Pygame.</p>
  <p>
    <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue">
    <img alt="Python 3.10-3.13" src="https://img.shields.io/badge/python-3.10--3.13-3776AB?logo=python&logoColor=white">
    <img alt="pygame 2.6+" src="https://img.shields.io/badge/pygame-2.6%2B-2EA043">
    <img alt="2 local players" src="https://img.shields.io/badge/players-2%20local-orange">
  </p>
  <p><b>English</b> · <a href="README.es.md">Español</a> · <a href="README.zh-CN.md">简体中文</a></p>
  <img src="docs/bomber-title.png" alt="Mini Bomber Friends" width="760">
</div>

## Games

| Game | Description | Folder |
|---|---|---|
| **Mini Bomber Friends** | Bomberman-style duel: one map, bombs, power-ups, neutral enemies, 6 characters and optional voice control. | [`bomber_friends/`](bomber_friends/) |
| **Classic game** | The first prototype: two players move around a wrapping screen; the round ends when they touch. | repository root |

<div align="center">
  <img src="docs/bomber-match.png" alt="Mini Bomber Friends" width="760">
</div>

## Mini Bomber Friends features

- **Local versus** for two players on one keyboard
- **Voice control** for player 1, recognized offline (Spanish commands)
- **Power-ups:** more bombs, longer blast range, more speed
- **Sound effects** and background music
- Resizable window and full screen

The in-game text is in Spanish. Rules and voice commands: [game guide](bomber_friends/README.md) (Spanish).

## Installation

You need Python 3.10 to 3.13 (pygame 2.6 has no packages for 3.14).

```bash
git clone https://github.com/magthx/pygame.git
cd pygame
python -m venv .venv
# Windows:       .venv\Scripts\activate
# macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Play

```bash
# Mini Bomber Friends
python bomber_friends/main.py

# Classic game
python main.py
```

Voice control is optional. To enable it, also install the voice libraries; the first run downloads a speech model (about 38 MB).

```bash
pip install -r bomber_friends/requirements.txt
```

## Controls

### Mini Bomber Friends

| Action | Player 1 | Player 2 |
|---|---|---|
| Move | `W` `A` `S` `D` | `↑` `←` `↓` `→` |
| Place bomb | `Space` | `Enter` |

`Esc` pause · `R` restart · `C` character select · `F11` full screen

### Classic game

Player 1 moves with `W` `A` `S` `D`, player 2 with the arrow keys, `Esc` pauses and the mouse works the menu.

## Project layout

```
.
├── main.py, game.py, player.py, menu.py, settings.py   # Classic game
├── assets/            # sprites
├── bomber_friends/    # Mini Bomber Friends
└── docs/              # screenshots
```

## License

Code under the [MIT License](LICENSE). Images and audio are not covered by it and belong to their authors. Fonts: Press Start 2P and VT323 ([SIL OFL](bomber_friends/assets/fonts/)). Music: CC0 tracks from [OpenGameArt](https://opengameart.org).
