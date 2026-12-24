"""Plays through the real window, without showing it. Run: python -m unittest"""

import os
import sys
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pygame                                           # noqa: E402

from trees import app as window                         # noqa: E402
from trees import engine, progress                      # noqa: E402
from trees.popups import Popup, SlotMenu                # noqa: E402


class AppTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        old = progress.progress_folder
        progress.progress_folder = lambda: Path(folder.name)
        self.addCleanup(setattr, progress, "progress_folder", old)
        self.app = window.App()

    def go(self, scene, items=(), marks=()):
        app = self.app
        app.game.calls = []
        app.game._enter(scene)
        app.game.state.items, app.game.state.marks = list(items), list(marks)
        app.page = app.keypad = None
        app.script = app.game.play()
        app.advance()
        self.settle()

    def settle(self):
        while isinstance(self.app.waiting, (engine.Wait, engine.Video)):
            self.app.skip()
            self.tick(.01)

    def tick(self, seconds):
        self.app.pass_time(seconds)
        self.app.update()
        self.app.draw()

    def key(self, key):
        self.app.handle(pygame.event.Event(pygame.KEYDOWN, key=key, unicode=chr(key) if key < 127 else ""))

    def test_papers_slide_away_before_the_story_goes_on(self):
        self.go("journal_page")
        self.assertIsNotNone(self.app.page)
        self.tick(1)
        self.key(pygame.K_SPACE)
        self.tick(Popup.OUT / 2)
        self.assertIsNotNone(self.app.page)
        self.assertTrue(0 < self.app.page.amount(self.app.now) < 1)
        self.tick(Popup.OUT)
        self.assertIsNone(self.app.page)

    def enter_code(self, code):
        self.go("keypad", marks=["electricity"])
        self.app.answer(0)
        self.settle()
        self.tick(1)
        for digit in code:
            self.key(ord(digit))
        self.key(pygame.K_RETURN)
        for _ in range(8):
            self.tick(.2)
        self.assertIsNone(self.app.keypad)
        self.settle()
        return self.app.game.scene.name

    def test_keypad(self):
        self.assertEqual(self.enter_code("1849562"), "inside_manager_office")
        self.assertEqual(self.enter_code("123"), "keypad")

    def test_saving_and_loading(self):
        self.go("factory_main", ["rope"], ["electricity"])
        self.app.save_slot(2)
        again = window.App()                    # close the game and open it again
        self.app = again
        self.assertIsNotNone(again.slots[2])
        self.go("bus_stop", ["hook"])
        again.load_slot(2)
        self.assertEqual(again.game.scene.name, "factory_main")
        self.assertEqual(again.game.state.items, ["rope"])
        self.assertEqual(again.game.state.marks, ["electricity"])
        self.assertEqual(again.art.name, "factory_inside_lit")

    def test_a_save_from_another_version_starts_its_scene_again(self):
        self.go("factory_main", ["rope"])
        self.app.save_slot(0)
        self.app.slots[0]["night"]["fingerprint"] = "older"
        self.app.load_slot(0)
        self.settle()
        self.assertEqual(self.app.game.scene.name, "factory_main")
        self.assertEqual(self.app.game.state.items, ["rope"])

    def test_replacing_a_save_takes_two_clicks(self):
        self.go("factory_main")
        self.app.save_slot(0)
        menu = SlotMenu(self.app.now, (0, 0, 0), self.app, saving=True)
        self.assertFalse(menu.pick(0))
        self.assertTrue(menu.pick(0))
        self.assertTrue(menu.pick(1))

    def test_no_pause_is_shorter_than_reading_it_takes(self):
        self.app.quick = False
        self.app.unread = 38
        self.app.on_wait(engine.Wait(3))
        self.assertAlmostEqual(self.app.until - self.app.now, window.reading_time(38))
        self.app.on_wait(engine.Wait(3))        # nothing new to read: the pause as written
        self.assertAlmostEqual(self.app.until - self.app.now, 3)

    def test_chases_give_time_to_read_first(self):
        self.go("chase_1")
        self.assertEqual(self.app.menu.time_left(self.app.now), 4)
        self.tick(1)
        self.assertEqual(self.app.menu.time_left(self.app.now), 4)
        self.tick(9)
        self.assertNotIsInstance(self.app.waiting, engine.Choose)

    def test_the_story_waits_behind_a_menu(self):
        self.go("chase_1")
        self.key(pygame.K_ESCAPE)
        for _ in range(40):
            self.tick(1)
        self.assertEqual(self.app.game.scene.name, "chase_1")
        self.assertIsInstance(self.app.waiting, engine.Choose)

    def test_every_document_opens(self):
        self.app.game.state.written = [1]
        for document in self.app.story.documents.values():
            self.assertTrue(self.app.open_document(document).picture(.4).get_width() > 50)

    def test_reading_a_paper_files_it(self):
        self.go("journal_page")
        self.assertEqual(self.app.game.state.found, ["grass_page"])


if __name__ == "__main__":
    unittest.main()
