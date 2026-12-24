"""Starts A Night Among the Trees."""

import sys
import traceback

from trees import TITLE
from trees.app import App
from trees.paths import progress_folder


def main():
    try:
        App().run()
    except Exception:
        folder = progress_folder()
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "crash.txt").write_text(traceback.format_exc(), encoding="utf-8")
        if sys.platform == "win32":     # there is no console to print to
            import ctypes
            ctypes.windll.user32.MessageBoxW(
                None, f"Something went wrong. The details are in:\n{folder / 'crash.txt'}", TITLE, 16)
        raise


if __name__ == "__main__":
    main()
