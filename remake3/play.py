"""Starts A Night Among the Trees."""

import sys
import traceback

from tape.paths import keep_folder


def main():
    try:
        from tape.app import App
        App().run()
    except Exception:
        folder = keep_folder()
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "crash.txt").write_text(traceback.format_exc(), encoding="utf-8")
        if sys.platform == "win32":
            import ctypes
            ctypes.windll.user32.MessageBoxW(None, "The tape jammed.\n\nThis game needs a graphics driver with OpenGL 3.3.\n"
                                             f"The details are in:\n{folder / 'crash.txt'}", "A Night Among the Trees", 16)
        raise


if __name__ == "__main__":
    main()
