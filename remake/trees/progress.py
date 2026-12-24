"""Saves and loads the player's progress as one small JSON file."""

import json
import os

from .paths import progress_folder


def load():
    path = progress_folder() / "progress.json"
    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
        return saved if isinstance(saved, dict) else {}
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        # Unreadable: set it aside instead of overwriting it, and start fresh.
        try:
            os.replace(path, path.with_suffix(".unreadable.json"))
        except OSError:
            pass
        return {}


def save(progress):
    folder = progress_folder()
    try:
        folder.mkdir(parents=True, exist_ok=True)
        unfinished = folder / "progress.tmp"
        unfinished.write_text(json.dumps(progress), encoding="utf-8")
        os.replace(unfinished, folder / "progress.json")
    except OSError:
        pass    # a full or read-only disk shouldn't stop the night
