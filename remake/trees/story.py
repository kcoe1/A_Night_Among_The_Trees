"""Reads the .story files into scenes. See story/HOW_TO_EDIT.md for the format."""

import re
from dataclasses import dataclass, field
from pathlib import Path


class StoryError(Exception):
    pass


@dataclass
class Step:
    """One line of a scene. Steps that contain other steps hold them in `cases`."""
    kind: str
    value: object = None
    cases: list = field(default_factory=list)      # [(test, [Step, ...]), ...]
    otherwise: list = None
    timeout: list = None
    seconds: float = None
    where: str = ""


@dataclass
class Scene:
    name: str
    place: str          # the file it lives in, e.g. "midnight_bus"
    steps: list


@dataclass
class Ending:
    number: int
    title: str
    hint: str
    entry: str          # what the player writes about it in the notebook
    solved: str         # what it says once they have worked out how to avoid it


@dataclass
class Document:
    """A paper the player can find and read again from the Documents screen."""
    name: str
    group: str
    title: str
    style: str = ""
    torn: bool = False
    steps: list = field(default_factory=list)


@dataclass
class Story:
    scenes: dict
    art: dict
    endings: dict
    documents: dict = field(default_factory=dict)


SIMPLE = {"goto", "call", "give", "take", "mark", "unmark", "art", "backdrop",
          "wait", "fadeout", "volume", "music", "count", "video", "read",
          "die", "ending", "list", "silence", "replay", "start", "rewind", "resume",
          "remember", "forget", "page", "mood", "write", "solve", "open"}
MENUS = {"ask", "keypad", "offer", "pick"}


# --- conditions -------------------------------------------------------------

def parse_condition(text):
    """"has rope and not marked figure or steps > 7" -> nested tuples."""
    def atom(part):
        part = part.strip()
        if part.startswith("not "):
            return ("not", atom(part[4:]))
        word, _, rest = part.partition(" ")
        if word in ("has", "marked", "remembers", "reached") and rest:
            return (word, rest.strip())
        found = re.fullmatch(r"(\w+) (=|>|<) (\d+)", part)
        if found:
            return ("number", found[1], found[2], int(found[3]))
        raise StoryError(f"I don't understand the condition '{part}'")

    any_of = [("and", [atom(p) for p in side.split(" and ")]) for side in text.split(" or ")]
    return ("or", any_of)


# --- scenes -----------------------------------------------------------------

def _lines(text, filename):
    for number, raw in enumerate(text.splitlines(), 1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if "\t" in raw:
            raise StoryError(f"{filename}:{number}: use spaces, not tabs")
        body = raw.lstrip(" ")
        yield len(raw) - len(body), body.rstrip(), f"{filename}:{number}"


def parse_story(text, filename="story"):
    place = Path(filename).stem
    lines = list(_lines(text, filename))
    scenes, at = [], 0

    def block(parent_indent):
        nonlocal at
        steps = []
        if at >= len(lines) or lines[at][0] <= parent_indent:
            return steps
        indent = lines[at][0]
        while at < len(lines) and lines[at][0] == indent:
            steps.append(step(indent, steps))
            if steps[-1] is None:
                steps.pop()
        if at < len(lines) and lines[at][0] > parent_indent:
            raise StoryError(f"{lines[at][2]}: the indentation doesn't line up")
        return steps

    def step(indent, before):
        nonlocal at
        _, body, where = lines[at]
        at += 1
        if body.startswith(">"):
            return Step("say", body[2:], where=where)
        word, _, rest = body.partition(" ")
        rest = rest.strip()
        if word == "if":
            return Step("if", cases=[(parse_condition(rest), block(indent))], where=where)
        if word in ("elif", "else"):
            if not before or before[-1].kind != "if":
                raise StoryError(f"{where}: '{word}' without an 'if' above it")
            if word == "elif":
                before[-1].cases.append((parse_condition(rest), block(indent)))
            else:
                before[-1].otherwise = block(indent)
            return None
        if word == "choose":
            found = re.fullmatch(r"(.*?)(?: within ([\d.]+))?", rest)
            menu = Step("choose", found[1], where=where)
            menu.seconds = float(found[2]) if found[2] else None
            return cases(menu, indent)
        if word in MENUS:
            return cases(Step(word, rest, where=where), indent)
        if word in SIMPLE:
            return Step(word, rest, where=where)
        raise StoryError(f"{where}: I don't know the instruction '{word}'")

    def cases(menu, parent_indent):
        nonlocal at
        while at < len(lines) and lines[at][0] > parent_indent:
            indent, body, where = lines[at]
            at += 1
            word, _, rest = body.partition(" ")
            if word == "*":
                found = re.fullmatch(r"(?:\[(.*?)\] )?(.*)", rest)
                test = parse_condition(found[1]) if found[1] else None
                menu.cases.append(((test, found[2]), block(indent)))
            elif word == "when":
                menu.cases.append((rest, block(indent)))
            elif word == "otherwise":
                menu.otherwise = block(indent)
            elif word == "timeout":
                menu.timeout = block(indent)
            else:
                raise StoryError(f"{where}: expected a choice here, not '{body}'")
        return menu

    while at < len(lines):
        indent, body, where = lines[at]
        if indent or not body.startswith("scene "):
            raise StoryError(f"{where}: expected 'scene <name>'")
        at += 1
        scenes.append(Scene(body[6:].strip(), place, block(0)))
    return scenes


def parse_endings(text):
    endings = {}
    for line in text.splitlines():
        if line.strip() and not line.startswith("#"):
            number, title, hint, entry, solved = (p.strip() for p in line.split("|"))
            endings[int(number)] = Ending(int(number), title, hint.replace(" / ", "\n"), entry,
                                          solved or entry)
    return endings


def parse_page(text):
    """"report torn as memo" -> ("report", True, "memo")."""
    style, _, name = text.partition(" as ")
    style, _, torn = style.partition(" ")
    return style, torn == "torn", name.strip()


def parse_documents(text):
    documents = {}
    for line in text.splitlines():
        if line.strip() and not line.startswith("#"):
            name, group, title = (p.strip() for p in line.split("|"))
            documents[name] = Document(name, group, title)
    return documents


def collect_documents(steps, documents):
    """Finds each "page ... as NAME" and keeps what is written on it, up to the "read"."""
    for n, step in enumerate(steps):
        if step.kind == "page":
            style, torn, name = parse_page(step.value)
            if name not in documents:
                raise StoryError(f"{step.where}: '{name}' is not in documents.txt")
            document = documents[name]
            document.style, document.torn = style, torn
            document.steps = []
            for line in steps[n + 1:]:
                if line.kind == "read":
                    break
                document.steps.append(line)
        for block in [b for _, b in step.cases] + [step.otherwise, step.timeout]:
            collect_documents(block or [], documents)


def load_story(folder):
    """Loads story/*.story, story/endings.txt and art/*.txt from `folder`."""
    folder = Path(folder)
    scenes = {}
    for path in sorted((folder / "story").glob("*.story")):
        for scene in parse_story(path.read_text(encoding="utf-8"), path.name):
            if scene.name in scenes:
                raise StoryError(f"{path.name}: there are two scenes called '{scene.name}'")
            scenes[scene.name] = scene
    art = {p.stem: p.read_text(encoding="utf-8").rstrip("\n")
           for p in (folder / "art").glob("*.txt")}
    endings = parse_endings((folder / "story" / "endings.txt").read_text(encoding="utf-8"))
    documents = parse_documents((folder / "story" / "documents.txt").read_text(encoding="utf-8"))
    for scene in scenes.values():
        collect_documents(scene.steps, documents)
    return Story(scenes, art, endings, documents)
