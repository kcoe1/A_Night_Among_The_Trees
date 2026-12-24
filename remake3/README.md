# A Night Among the Trees: the rental (Remake 3)

You are riding the Midnight Bus. Somebody left a rental tape on the seat across from you.

This is **side one**: about 15 minutes, from the bus and back to it.

## Playing

- **Windows:** open `A Night Among the Trees 3.exe`.
- **From the code:** Python 3.12, `pip install pygame==2.6.1 moderngl==5.13.0 numpy`, then `python play.py`.

| Control | What it does |
| --- | --- |
| Mouse, W A S D | Look and walk (Shift runs) |
| E, or left click | Use, talk, next line |
| F | Light. It drains, and comes back when it's off or you're near a lamp |
| Hold right mouse, or Tab | Watch the handheld television |
| Mouse wheel, or Q | Change channel |
| Esc | Pause |
| F11 | Full screen |

If the picture is too rough, or flashing bothers you, set **Tracking** to **Clean** in the menu.
Your place is kept by itself in `%APPDATA%\A Night Among the Trees 3`.

## The code

| File | What it does |
| --- | --- |
| `tape/story.py` | Everything anybody says or reads. Start here to change words |
| `tape/world.py` | Where everything is |
| `tape/game.py` | What happens |
| `tape/app.py` | Window, controls, menus, the words on the glass |
| `tape/render.py`, `tape/shaders.py` | Drawing the woods, and the television they're seen through |
| `tools/` | Makes the pictures and the sounds |
| `tests/` | Plays the whole tape without a window: `python -m unittest discover tests` |

Fonts: VT323 and Bebas Neue (SIL Open Font License, in `assets/fonts`). Music and the missing persons
video are from the original game.
