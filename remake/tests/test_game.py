"""Checks the story for loose ends, then plays it at random. Run: python -m unittest"""

import json
import os
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame                                       # noqa: E402

from trees import engine, look                       # noqa: E402
from trees.engine import Ask, Choose, Game           # noqa: E402
from trees.pages import PaperPage                   # noqa: E402
from trees.story import Step, load_story, parse_page                  # noqa: E402

STORY = load_story(ROOT)
TYPED = ["1849562", "306", "094", "007", "", "finale", "i want to come back", "hello"]


def every_step(steps):
    for step in steps:
        yield step
        for block in [b for _, b in step.cases] + [step.otherwise, step.timeout]:
            yield from every_step(block or [])


STEPS = [(scene, step) for scene in STORY.scenes.values() for step in every_step(scene.steps)]


def play(game, choices, luck, answer=None, script=None):
    """Plays on at random and returns the script, so it can be continued."""
    script = script or game.play()
    while choices:
        event = script.send(answer)
        answer = None
        if isinstance(event, Choose):
            choices -= 1
            answer = luck.randrange(len(event.options))
            if event.seconds and luck.random() < .2:
                answer = None
            elif event.allows_unlisted and luck.random() < .1:
                answer = engine.UNLISTED
        elif isinstance(event, Ask):
            choices -= 1
            answer = luck.choice(TYPED)
    return script


class StoryTest(unittest.TestCase):
    def test_every_scene_named_exists(self):
        for scene, step in STEPS:
            if step.kind in ("goto", "call"):
                self.assertIn(step.value, STORY.scenes, f"in scene {scene.name}")

    def test_every_picture_and_track_exists(self):
        for scene, step in STEPS:
            if step.kind in ("art", "backdrop"):
                self.assertIn(step.value, STORY.art, f"in scene {scene.name}")
            if step.kind == "mood":
                self.assertIn(step.value, look.LIGHTS, f"in scene {scene.name}")
            if step.kind == "page":
                self.assertIn(parse_page(step.value)[0], look.PAGES, f"in scene {scene.name}")
            if step.kind == "music":
                track = ROOT / "assets" / "audio" / f"{step.value.split()[0]}.ogg"
                self.assertGreater(track.stat().st_size, 5000, track.name)

    def test_every_place_has_colours(self):
        for scene in STORY.scenes.values():
            self.assertIn(scene.place, look.PLACES)

    def test_twenty_endings(self):
        self.assertEqual(list(STORY.endings), list(range(1, 21)))


    def test_every_ending_has_a_journal_entry(self):
        for ending in STORY.endings.values():
            self.assertTrue(ending.title and ending.entry, ending.number)


class JournalTest(unittest.TestCase):
    def test_titles_share_a_page_with_their_text(self):
        pygame.init()
        pygame.display.set_mode((10, 10))
        for seed in range(25):
            endings = random.Random(seed).sample(list(STORY.endings.values()), 20)
            for scale in (.7, 1, 1.5):
                page, written = PaperPage("player", False, 0), []
                page._write_line = lambda sheet, text, *_: written.append((id(sheet), text))
                for ending in endings:
                    page.write(ending.title, heading=True)
                    page.write(ending.entry)
                    page.write("")
                page.picture(scale)
                rows = iter(written)
                for ending in endings:
                    title = body = ""
                    while title != ending.title:
                        sheet, text = next(rows)
                        title = f"{title} {text}".strip()
                    title_sheet = sheet
                    while body != ending.entry:
                        sheet, text = next(rows)
                        if not body:
                            self.assertEqual(sheet, title_sheet, ending.title)
                        body = f"{body} {text}".strip()


class PlayTest(unittest.TestCase):
    def test_journal_catches_up_once(self):
        game = Game(STORY)
        game.state.endings = [13, 1, 1]
        self.assertEqual(game.number("unwritten"), 2)
        list(game._do_write(None))
        titles = [say.text for say in game._do_list(Step("list", "entries")) if say.heading]
        self.assertEqual(titles, ["A Watery Grave", "A Night Among the Trees"])
        self.assertEqual(game.number("unwritten"), 0)

    def test_journal_changes_once_a_challenge_is_solved(self):
        game = Game(STORY)
        game.state.written = [8]
        game.state.marks, game.state.items = [], ["gloves"]
        game._enter("power_choice")
        script = game.play()
        event = next(script)
        while not isinstance(event, Choose):
            event = next(script)
        entry = [say.text for say in game._do_list(Step("list", "entries"))][1]
        self.assertEqual(entry, STORY.endings[8].entry)
        script.send(0)
        while not isinstance(next(script), Choose):
            pass
        again = Game(STORY)
        again.restore(json.loads(json.dumps({**game.export(), "endings": [8]})))
        entry = [say.text for say in again._do_list(Step("list", "entries"))][1]
        self.assertEqual(entry, STORY.endings[8].solved)
        self.assertNotEqual(STORY.endings[8].entry, STORY.endings[8].solved)

    def test_every_second_version_can_be_reached(self):
        solved = {int(step.value) for _, step in STEPS if step.kind == "solve"}
        self.assertEqual(solved, {n for n, e in STORY.endings.items() if e.solved != e.entry})

    def test_journal_is_in_ending_order(self):
        game = Game(STORY)

        def ride(*reached):
            """Reaches some endings, then sits on the bus and reads the journal."""
            game.state.endings.extend(reached)
            game.calls = []
            game._enter("seat")
            script = game.play()
            event = next(script)
            while not isinstance(event, Choose):
                event = next(script)
            game.calls = []
            game._enter("own_entries")
            titles, script = [], game.play()
            for event in script:
                if isinstance(event, engine.Read):
                    return titles
                if isinstance(event, engine.Say) and event.heading:
                    titles.append(event.text)

        names = {n: e.title for n, e in STORY.endings.items()}
        self.assertEqual(ride(13), [names[13]])
        self.assertEqual(ride(7, 2), [names[n] for n in (2, 7, 13)])
        saved = json.loads(json.dumps(game.export()))
        game = Game(STORY)
        game.restore(saved)
        self.assertEqual(ride(13, 1), [names[n] for n in (1, 2, 7, 13)])

    def test_random_nights_never_stop(self):
        found = set()
        for seed in range(400):
            game = Game(STORY)
            play(game, 150, random.Random(seed))
            found |= set(game.state.endings)
        self.assertGreater(len(found), 10)

    def test_progress_survives_closing_the_game(self):
        resumed = 0
        for seed in range(150):
            luck = random.Random(seed)
            game = Game(STORY)
            play(game, luck.randrange(5, 60), luck)
            saved = json.loads(json.dumps(game.export()))
            again = Game(STORY)
            again.restore(saved)
            self.assertEqual(again.state.endings, game.state.endings)
            if again.saved_night:
                night = again.saved_night
                for _ in again._return_to(night):
                    pass
                self.assertEqual(again.state.items, night["items"])
                again.scene = STORY.scenes[night["scene"]]
                play(again, 40, luck)
                resumed += 1
        self.assertGreater(resumed, 50)

    def test_going_back_after_dying(self):
        tried = 0
        for seed in range(200):
            luck, game = random.Random(seed), Game(STORY)
            script, answer, before, moment = game.play(), None, None, None
            for _ in range(6000):
                event = script.send(answer)
                answer = None
                if isinstance(event, Ask):
                    answer = luck.choice(TYPED)
                elif isinstance(event, Choose):
                    if "Go back to just before it happened." in event.options:
                        deaths, items = list(game.state.endings), game.checkpoint["items"]
                        event = script.send(event.options.index("Go back to just before it happened."))
                        while not isinstance(event, Choose):
                            event = next(script)
                        self.assertEqual(event.options, before)
                        self.assertEqual(game.state.items, items)
                        self.assertNotEqual(game.art, "game_over")
                        self.assertEqual(game.state.endings, deaths)
                        tried += 1
                        break
                    if game.checkpoint is not moment:   # choosing an item isn't a return point
                        moment, before = game.checkpoint, event.options
                    answer = luck.randrange(len(event.options))
        self.assertGreater(tried, 50)


if __name__ == "__main__":
    unittest.main()
