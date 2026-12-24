"""Where the game finds its files, and where it keeps the player's progress."""

import os
import sys
from pathlib import Path

# PyInstaller unpacks the game's files to a temporary folder and names it here.
RESOURCES = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))


def progress_folder():
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home()))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return base / "A Night Among the Trees"
