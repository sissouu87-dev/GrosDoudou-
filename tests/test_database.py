import sqlite3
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
            reopened.get_stats(101),
            {"hugs": 1, "pets": 1, "smashes": 1, "hunger": 0, "xp": 0},
        )

    def test_unknown_action_does_not_change_stats(self) -> None:
        with self.assertRaises(ValueError):
            self.database.record(101, "unknown")

        self.assertEqual(
            self.database.get_stats(101),
            {"hugs": 0, "pets": 0, "smashes": 0, "hunger": 0, "xp": 0},
        )

    def test_leaderboard_uses_affection_and_is_limited(self) -> None:
        self.database.record(102, "hugs")
        self.database.record(102, "pets")
        self.database.record(101, "hugs")
        self.database.record(103, "smashes")

        self.assertEqual(self.database.get_leaderboard(limit=1), [(102, 2)])
        self.assertEqual(self.database.get_leaderboard(), [(102, 2), (101, 1)])

    def test_nourishing_persists_rewards_and_history(self) -> None:
        self.assertEqual(self.database.nourish(101, food="pizza"), (10, 5))
        self.assertEqual(
            self.database.nourish(
                101, member_id=202, member_name="Membre sympa"
            ),
            (50, 25),
        )
        reopened = Database(self.database.path)
        self.assertEqual(
            reopened.get_stats(101),
            {"hugs": 0, "pets": 0, "smashes": 0, "hunger": 60, "xp": 30},
        )
        with reopened._connect() as connection:
            rows = connection.execute(
                """
                SELECT kind, target_name, target_user_id, hunger_gained, xp_gained
                FROM feedings ORDER BY id
                """
            ).fetchall()
        self.assertEqual(
            rows,
            [
                ("food", "pizza", None, 10, 5),
                ("member", "Membre sympa", 202, 50, 25),
            ],
        )

    def test_nourishing_requires_exactly_one_valid_option(self) -> None:
        with self.assertRaises(ValueError):
            self.database.nourish(101)
        with self.assertRaises(ValueError):
            self.database.nourish(101, food="pizza", member_id=202, member_name="X")
        with self.assertRaises(ValueError):
            self.database.nourish(101, food=" ")

        self.assertEqual(
            self.database.get_stats(101),
            {"hugs": 0, "pets": 0, "smashes": 0, "hunger": 0, "xp": 0},
        )

    def test_existing_database_is_migrated_without_losing_stats(self) -> None:
        path = Path(self.temp_dir.name) / "legacy.sqlite3"
        with sqlite3.connect(path) as connection:
            connection.execute(
                """
                CREATE TABLE user_stats (
                    user_id INTEGER PRIMARY KEY,
                    hugs INTEGER NOT NULL DEFAULT 0,
                    pets INTEGER NOT NULL DEFAULT 0,
                    smashes INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            connection.execute(
                "INSERT INTO user_stats (user_id, hugs) VALUES (101, 3)"
            )

        migrated = Database(path)

        self.assertEqual(
            migrated.get_stats(101),
            {"hugs": 3, "pets": 0, "smashes": 0, "hunger": 0, "xp": 0},
        )
        self.assertEqual(migrated.nourish(101, food="soupe"), (10, 5))

    def test_leaderboard_rejects_nonpositive_limit(self) -> None:
        with self.assertRaises(ValueError):
            self.database.get_leaderboard(limit=0)


if __name__ == "__main__":
    unittest.main()
