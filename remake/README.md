# A Night Among the Trees

A text adventure with twenty endings.

## Playing

- **On Windows:** open `A Night Among the Trees.exe`. Nothing needs installing.
- **From the code:** install Python 3.12, then run `pip install pygame==2.6.1` and `python play.py`.

| Key | What it does |
| --- | --- |
| Click, or 1-9 | Pick a choice |
| Arrows, then Enter | Pick a choice |
| Space, or click | Skip a pause |
| Mouse wheel, Page Up / Page Down | Reread earlier text |
| Esc | Menu: save, load, documents, sound, full screen, quit |
| D | The documents you have found |
| M | Sound on or off |
| Q | Shorten pauses on text you have already read |
| F11 | Full screen |

There are six save slots in the menu. A save goes back to the last choice you were given.
The night in progress, endings and documents are also saved by themselves in `%APPDATA%\A Night Among the Trees\progress.json`.
Delete that file to start from nothing.

## Changing the story

The story is in `story/`, one text file per place, and the drawings are in `art/`.
Neither needs any programming: see [HOW_TO_EDIT.md](story/HOW_TO_EDIT.md).
Every wording fix made to the original text is listed in [TEXT_CHANGES.md](TEXT_CHANGES.md).

## Building the .exe

On Windows, double-click `build.bat`. The game appears in `dist/`.

## The code

| File | What it does |
| --- | --- |
| `trees/story.py` | Reads the `.story` files |
| `trees/engine.py` | Follows the story; knows nothing about windows or sound |
| `trees/app.py`, `trees/panels.py`, `trees/pages.py` | The window, and the papers you read |
| `trees/light.py` | How the colours drift from one moment to the next |
| `tools/make_papers.py` | Draws the paper textures and the newspaper photo |
| `trees/popups.py` | The menu, save slots, documents screen and keypad |
| `trees/look.py` | Colours, fonts and handwriting |
| `trees/audio.py`, `trees/progress.py` | Sound, and saved progress |
| `tests/` | Checks for loose ends, plays at random and tries the window: `python -m unittest discover tests` |

Fonts: Spectral, Patrick Hand, Caveat, Shadows Into Light, Courier Prime, Kalam, Tinos, UnifrakturCook (SIL Open Font License) Homemade Apple (Apache License) and DejaVu Sans Mono; licences are in `assets/fonts/`.
