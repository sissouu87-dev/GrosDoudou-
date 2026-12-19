import tempfile
import unittest
from pathlib import Path

from database import Database


class DatabaseTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = Database(Path(self.temp_dir.name) / "stats.sqlite3")

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_records_each_action_and_persists_between_instances(self) -> None:
        self.database.record(101, "hugs")
        self.database.record(101, "pets")
        self.database.record(101, "smashes")
        reopened = Database(self.database.path)

        self.assertEqual(
            reopened.get_stats(101), {"hugs": 1, "pets": 1, "smashes": 1}
        )

    def test_unknown_action_does_not_change_stats(self) -> None:
        with self.assertRaises(ValueError):
            self.database.record(101, "unknown")

        self.assertEqual(
            self.database.get_stats(101), {"hugs": 0, "pets": 0, "smashes": 0}
        )

    def test_leaderboard_uses_affection_and_is_limited(self) -> None:
        self.database.record(102, "hugs")
        self.database.record(102, "pets")
        self.database.record(101, "hugs")
        self.database.record(103, "smashes")

        self.assertEqual(self.database.get_leaderboard(limit=1), [(102, 2)])
        self.assertEqual(self.database.get_leaderboard(), [(102, 2), (101, 1)])

    def test_leaderboard_rejects_nonpositive_limit(self) -> None:
        with self.assertRaises(ValueError):
            self.database.get_leaderboard(limit=0)


if __name__ == "__main__":
    unittest.main()
