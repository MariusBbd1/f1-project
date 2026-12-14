import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import f1_core
import i2c_link as link
import level
from db import Database
from fake_arduino import FakeBus
from mqtt import Publisher


def result(time_ms, flags=0):
    return link.Result(1, link.START_F1, flags, time_ms, 1000, 1, 0, 0)


class LevelTest(unittest.TestCase):
    def test_levels(self):
        self.assertEqual([level.level_of(s) for s in (0, 39.9, 40, 69.9, 70)], [1, 1, 2, 2, 3])

    def test_anticipation_is_false_start(self):
        self.assertEqual(level.game_score(result(80)), 0)

    def test_only_timeouts(self):
        self.assertEqual(level.evaluate([result(0, link.TIMEOUT)] * 5), 0)

    def test_penalty(self):
        clean = level.evaluate([result(250)] * 5)
        self.assertEqual(level.evaluate([result(250)] * 4 + [result(0, link.FALSE_START)]), clean - 20)


class GameTest(unittest.TestCase):
    def test_full_game_both_modes(self):
        for mode in (link.TRAINING, link.COMPETITION):
            db = Database(":memory:")
            score = f1_core.run_game(link.Arduino(FakeBus(mode, seed=1)), db, Publisher(enabled=False), pause=0)
            self.assertTrue(0 <= score <= 100)

    def test_corrupted_frame_rejected(self):
        class BadBus:
            def read(self, register, length):
                return bytes([1, 2, 0])

        with self.assertRaises(IOError):
            link.Arduino(BadBus()).status()


if __name__ == "__main__":
    unittest.main()
