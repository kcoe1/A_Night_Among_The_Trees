"""Plays the story. Knows nothing about windows, sound or fonts.

Game.play() is a generator: it yields events (say this, show that art, wait,
ask the player to choose) and the user interface sends back the player's
answer. Moving between scenes replaces the current scene, so the game can run
forever without piling up calls.
"""

import copy
import hashlib
from dataclasses import dataclass, field

from .story import StoryError, parse_page

FIRST_SCENE = "main"
DEATH_SCENE = "game_over"
LASTING = {"deaths", "deaths_explained", "good_endings",
           "power_starts", "compass_starts", "lab_starts"}   # survive dying and closing
OUTSIDE_PLACES = {"title", "endings", "credits"}             # not part of a night
UNLISTED = -1       # the player pressed a number that isn't on the menu


@dataclass
class Say:
    text: str
    heading: bool = False


@dataclass
class Art:
    name: str


@dataclass
class Backdrop(Art):
    """Art put back when returning to a place, without being part of the text."""


@dataclass
class Place:
    name: str


@dataclass
class Mood:
    """Recolours the window for a moment in the story."""
    name: str


@dataclass
class Page:
    """Opens a sheet of paper: text goes onto it until the next Read is answered."""
    style: str      # one of look.PAGES
    torn: bool      # ripped out of something


@dataclass
class Wait:
    seconds: float


@dataclass
class Music:
    name: str
    loop: bool
    volume: float = None


@dataclass
class Volume:
    level: float


@dataclass
class Fadeout:
    seconds: float


@dataclass
class Silence:
    pass


@dataclass
class Replay:
    pass


@dataclass
class Video:
    name: str


@dataclass
class Read:
    """Wait for the player to finish reading."""
    prompt: str


@dataclass
class Choose:
    """Answer with the option's position, UNLISTED, or None when time ran out."""
    prompt: str
    options: list
    seconds: float = None
    grid: bool = False
    allows_unlisted: bool = False


@dataclass
class Ask:
    """Answer with whatever the player typed."""
    prompt: str
    codes: tuple = ()       # the right answers, for a keypad to turn green


@dataclass
class Open:
    """Opens the load or documents screen."""
    screen: str


@dataclass
class State:
    items: list = field(default_factory=list)
    marks: list = field(default_factory=list)
    numbers: dict = field(default_factory=dict)
    memories: dict = field(default_factory=dict)
    endings: list = field(default_factory=list)
    written: list = field(default_factory=list)     # endings in the player's own journal
    found: list = field(default_factory=list)       # documents that have been read
    solved: list = field(default_factory=list)      # endings the player knows how to avoid


class Game:
    def __init__(self, story):
        self.story = story
        self.state = State()
        self.ending = None
        self.place = None
        self.calls = []     # each call holds a list of [steps, position]
        self.music = None
        self.art = None
        self.mood = None
        self.on_page = False
        self.recent = []            # what was said since the last choice
        self.checkpoint = None      # the night as it was at the last choice
        self.saves = 0              # how many save slots are in use
        self.saved_night = None     # a checkpoint from an earlier session
        self.carried = ([], {})     # items and memories the last death left you
        self._index_steps()
        self._enter(FIRST_SCENE)

    # --- moving around ---

    def _enter(self, name, call=False):
        if name not in self.story.scenes:
            raise StoryError(f"There is no scene called '{name}'")
        scene = self.story.scenes[name]
        frames = [[scene.steps, 0]]
        if call or not self.calls:
            self.calls.append(frames)
        else:
            self.calls[-1] = frames
        self.scene = scene

    def _next_step(self):
        while self.calls:
            frames = self.calls[-1]
            while frames:
                steps, position = frames[-1]
                if position < len(steps):
                    frames[-1][1] += 1
                    return steps[position]
                frames.pop()
            self.calls.pop()
        raise StoryError(f"The story stops after scene '{self.scene.name}'")

    def _inside(self, steps):
        if steps:
            self.calls[-1].append([steps, 0])

    # --- conditions ---

    def number(self, name):
        if name == "endings":
            return len(self.state.endings)
        if name == "written":
            return len(self.state.written)
        if name == "documents":
            return len(self.state.found)
        if name == "saves":
            return self.saves
        if name == "unwritten":
            return len(set(self.state.endings) - set(self.state.written))
        if name == "checkpoint":
            return int(self.checkpoint is not None)
        if name == "saved_night":
            return int(self.saved_night is not None)
        return self.state.numbers.get(name, 0)

    def is_true(self, test):
        kind, *rest = test
        if kind == "or":
            return any(self.is_true(t) for t in rest[0])
        if kind == "and":
            return all(self.is_true(t) for t in rest[0])
        if kind == "not":
            return not self.is_true(rest[0])
        if kind == "has":
            return rest[0] in self.state.items
        if kind == "marked":
            return rest[0] in self.state.marks
        if kind == "reached":
            return int(rest[0]) in self.state.endings
        if kind == "remembers":
            topic, _, detail = rest[0].partition(" ")
            known = self.state.memories.get(topic, [])
            return detail in known if detail else bool(known)
        name, sign, value = rest
        current = self.number(name)
        return {"=": current == value, ">": current > value, "<": current < value}[sign]

    # --- playing ---

    def play(self):
        while True:
            if self.scene.place != self.place:
                self.place, self.mood = self.scene.place, None
                yield Place(self.place)
            step = self._next_step()
            yield from getattr(self, "_do_" + step.kind)(step)

    # --- checkpoints and saving ---

    def _index_steps(self):
        """Gives every list of steps an address, so a position can be saved to disk."""
        self._address, self._steps_at = {}, {}

        def index(steps, address):
            self._address[id(steps)] = address
            self._steps_at[address] = steps
            for i, step in enumerate(steps):
                inner = [block for _, block in step.cases] + [step.otherwise, step.timeout]
                for j, block in enumerate(inner):
                    if block is not None:
                        index(block, f"{address}/{i}.{j}")

        for scene in self.story.scenes.values():
            index(scene.steps, scene.name)
        addresses = "\n".join(f"{a} {len(s)}" for a, s in self._steps_at.items())
        self.fingerprint = hashlib.sha1(addresses.encode()).hexdigest()

    def _set_checkpoint(self):
        """Remembers this moment. The current step is repeated when returning to it."""
        calls = [[[self._address[id(steps)], at] for steps, at in frames]
                 for frames in self.calls]
        calls[-1][-1][1] -= 1
        self.checkpoint = copy.deepcopy({
            "calls": calls, "scene": self.scene.name, "items": self.state.items,
            "marks": self.state.marks, "memories": self.state.memories,
            "numbers": {k: v for k, v in self.state.numbers.items() if k not in LASTING},
            "music": self.music, "art": self.art,
            "mood": self.mood, "recent": self.recent, "fingerprint": self.fingerprint})

    def _return_to(self, moment):
        moment = copy.deepcopy(moment)
        if moment.get("fingerprint", self.fingerprint) == self.fingerprint:
            self.calls = [[[self._steps_at[address], at] for address, at in frames]
                          for frames in moment["calls"]]
            self.scene = self.story.scenes[moment["scene"]]
        else:       # saved by another version of the story: start its scene again
            name = moment["calls"][0][0][0].partition("/")[0]
            self.calls, moment["recent"] = [], []
            self._enter(name if name in self.story.scenes else "bus_stop")
        state = self.state
        state.items, state.marks = moment["items"], moment["marks"]
        state.memories = moment["memories"]
        lasting = {k: v for k, v in state.numbers.items() if k in LASTING}
        state.numbers = {**moment["numbers"], **lasting}
        self.place = self.scene.place
        yield Place(self.place)
        self.mood, self.art = moment["mood"], moment["art"]
        self.music, self.recent = moment["music"], moment["recent"]
        if self.mood:
            yield Mood(self.mood)
        if moment["music"]:
            yield Music(*moment["music"])
        if moment["art"] in self.story.art:
            yield Backdrop(moment["art"])
        for line in list(self.recent):
            yield Say(line)
        steps, at = self.calls[-1][-1]
        if steps[at].kind == "choose" and steps[at].seconds:
            yield Read("Press enter when you're ready to run.")

    def play_from(self, night):
        """Like play(), but starts from a saved night."""
        yield from self._return_to(night)
        yield from self.play()

    def _do_rewind(self, step):
        yield from self._return_to(self.checkpoint)

    def _do_resume(self, step):
        night, self.saved_night = self.saved_night, None
        yield from self._return_to(night)

    def export(self):
        """Everything worth keeping when the window is closed, ready for JSON."""
        in_a_night = self.place not in OUTSIDE_PLACES
        items, memories = self.carried
        return {
            "endings": self.state.endings, "written": self.state.written,
            "solved": self.state.solved, "found": self.state.found,
            "numbers": {k: v for k, v in self.state.numbers.items() if k in LASTING},
            "items": items, "memories": memories, "fingerprint": self.fingerprint,
            "night": self.checkpoint if in_a_night else self.saved_night,
        }

    def restore(self, saved):
        self.state.endings = [n for n in saved.get("endings", []) if n in self.story.endings]
        self.state.written = [n for n in saved.get("written", []) if n in self.state.endings]
        self.state.solved = [n for n in saved.get("solved", []) if n in self.story.endings]
        self.state.numbers = dict(saved.get("numbers", {}))
        self.state.items = list(saved.get("items", []))
        self.state.memories = dict(saved.get("memories", {}))
        self.carried = (list(self.state.items), copy.deepcopy(self.state.memories))
        self.state.found = [n for n in saved.get("found", []) if n in self.story.documents]
        self.saved_night = saved.get("night")
        if self.saved_night:
            self.saved_night.setdefault("fingerprint", saved.get("fingerprint"))

    def _fill_in(self, text):
        if "{" not in text or not self.ending:
            return text
        ending = self.story.endings[self.ending]
        return (text.replace("{ending}", str(ending.number))
                .replace("{title}", ending.title).replace("{hint}", ending.hint))

    def _do_say(self, step):
        for line in self._fill_in(step.value).split("\n"):
            if not self.on_page:
                self.recent.append(line)
            yield Say(line)

    def _do_page(self, step):
        style, torn, name = parse_page(step.value)
        self.on_page = True
        self._find(name)
        yield Page(style, torn)

    def _find(self, name):
        if name not in self.state.found:
            self.state.found.append(name)

    def read_document(self, document):
        """What is written on a document, for the Documents screen."""
        for step in document.steps:
            if step.kind == "say":
                yield Say(step.value)
            elif step.kind == "art":
                yield Art(step.value)
            elif step.kind == "list":
                yield from self._do_list(step)

    def _do_open(self, step):
        yield Open(step.value)

    def _do_mood(self, step):
        self.mood = step.value
        yield Mood(step.value)

    def _do_art(self, step):
        if not self.on_page:
            self.art = step.value
        yield Art(step.value)

    def _do_backdrop(self, step):
        self.art = step.value
        yield Backdrop(step.value)

    def _do_wait(self, step):
        yield Wait(float(step.value))

    def _do_music(self, step):
        name, how, *rest = step.value.split()
        event = Music(name, how == "loop", float(rest[1]) if rest else None)
        self.music = [event.name, event.loop, event.volume]
        yield event

    def _do_volume(self, step):
        yield Volume(float(step.value))

    def _do_fadeout(self, step):
        yield Fadeout(float(step.value))

    def _do_silence(self, step):
        yield Silence()

    def _do_replay(self, step):
        yield Replay()

    def _do_video(self, step):
        yield Video(step.value)

    def _do_read(self, step):
        yield Read(step.value)
        self.on_page = False

    def _do_goto(self, step):
        self._enter(step.value)
        yield from ()

    def _do_call(self, step):
        self._enter(step.value, call=True)
        yield from ()

    def _do_die(self, step):
        self.ending = int(step.value)
        self._enter(DEATH_SCENE)
        yield from ()

    def _do_ending(self, step):
        """Records an ending: the one given, or the one the player just reached."""
        self.ending = int(step.value or self.ending)
        self.state.endings.append(self.ending)
        yield from ()

    def _do_give(self, step):
        self.state.items.append(step.value)
        yield from ()

    def _do_take(self, step):
        self.state.items.remove(step.value)
        yield from ()

    def _do_mark(self, step):
        self.state.marks.append(step.value)
        yield from ()

    def _do_unmark(self, step):
        self.state.marks.remove(step.value)
        yield from ()

    def _do_count(self, step):
        name, sign, amount = step.value.split()
        if name == "checkpoint":        # "count checkpoint = 0" rules out going back
            self.checkpoint = None
            return
        old = self.number(name)
        self.state.numbers[name] = {"=": 0, "+": old, "-": old}[sign] + (
            -int(amount) if sign == "-" else int(amount))
        yield from ()

    def _do_remember(self, step):
        topic, detail = step.value.split()
        self.state.memories.setdefault(topic, []).append(detail)
        yield from ()

    def _do_forget(self, step):
        # Drops every other memory, starting with the oldest. After a death the
        # original game could hold on to an older one, and this keeps that.
        del self.state.memories.get(step.value, [])[::2]
        yield from ()

    def _do_start(self, step):
        """"start over": what dying resets. "recall" lets items survive once."""
        self.state.numbers["deaths"] = self.number("deaths") + 1
        self.state.numbers["steps"] = 0
        if "recall" not in self.state.marks:
            self.state.items.clear()
        self.state.marks.clear()
        self.carried = (list(self.state.items), copy.deepcopy(self.state.memories))
        yield from ()

    def _do_write(self, step):
        """"write entries": the player's journal catches up with the endings so far."""
        for number in self.state.endings:
            if number not in self.state.written:
                self.state.written.append(number)
        self._find("own_entries")
        yield from ()

    def _do_solve(self, step):
        """"solve 8": the player got past ending 8. Remembered from night to night."""
        if int(step.value) not in self.state.solved:
            self.state.solved.append(int(step.value))
        yield from ()

    def _do_list(self, step):
        if step.value == "items":
            for item in self.state.items:
                yield Say(item)
        elif step.value == "entries":
            for number in sorted(self.state.written):
                ending = self.story.endings[number]
                yield Say(ending.title, heading=True)
                yield Say(ending.solved if number in self.state.solved else ending.entry)
                yield Say("")
        else:
            for number in self.state.endings:
                title = self.story.endings[number].title
                yield Say(f"Ending {number}: {title}" if title else f"Ending {number}")

    def _do_if(self, step):
        for test, steps in step.cases:
            if self.is_true(test):
                self._inside(steps)
                break
        else:
            self._inside(step.otherwise)
        yield from ()

    def _do_choose(self, step):
        shown = [(label, steps) for (test, label), steps in step.cases
                 if test is None or self.is_true(test)]
        if self.scene.place not in OUTSIDE_PLACES:
            self._set_checkpoint()
        answer = yield Choose(step.value, [label for label, _ in shown], step.seconds,
                              allows_unlisted=step.otherwise is not None)
        self.recent = []
        if answer is None:
            self._inside(step.timeout)
        elif answer == UNLISTED:
            self._inside(step.otherwise)
        else:
            self._inside(shown[answer][1])

    def _pick_case(self, step, answer):
        for test, steps in step.cases:
            if test == "anything" or test.lower() == answer.lower() \
                    or (test == "blank" and not answer.strip()) \
                    or (test == "odd" and answer.strip()[-1:] in tuple("13579")):
                return self._inside(steps)
        self._inside(step.otherwise)

    def _do_ask(self, step):
        answer = yield Ask(step.value)
        self._pick_case(step, answer)

    def _do_keypad(self, step):
        codes = tuple(test for test, _ in step.cases if test.isdigit())
        answer = yield Ask(step.value, codes)
        self._pick_case(step, answer)

    def _do_offer(self, step):
        items = list(dict.fromkeys(self.state.items))
        answer = yield Choose(step.value, items, allows_unlisted=step.otherwise is not None)
        if answer == UNLISTED:
            self._inside(step.otherwise)
        else:
            self._pick_case(step, items[answer])

    def _do_pick(self, step):
        """"pick ending": a grid of every ending, plus a way out."""
        numbers = list(self.story.endings)
        prompt = step.value.partition(" ")[2]
        options = [str(n) for n in numbers] + ["No, thanks."]
        answer = yield Choose(prompt, options, grid=True)
        if answer in (UNLISTED, len(numbers)):
            self._inside(step.otherwise)
        else:
            self.ending = numbers[answer]
            self._pick_case(step, str(self.ending))
