import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


class Database:
    ACTIONS = ("hugs", "pets", "smashes")

    def __init__(self, path: str | Path):
        self.path = str(path)
        if self.path == ":memory:":
            raise ValueError("La base SQLite doit utiliser un chemin de fichier.")
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS user_stats (
                    user_id INTEGER PRIMARY KEY,
                    hugs INTEGER NOT NULL DEFAULT 0,
                    pets INTEGER NOT NULL DEFAULT 0,
                    smashes INTEGER NOT NULL DEFAULT 0
                )
                """
            )

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.path, timeout=10)
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def record(self, user_id: int, action: str) -> None:
        if action not in self.ACTIONS:
            raise ValueError(f"Action inconnue : {action}")
        with self._connect() as connection:
            connection.execute(
                "INSERT OR IGNORE INTO user_stats (user_id) VALUES (?)", (user_id,)
            )
            connection.execute(
                f"UPDATE user_stats SET {action} = {action} + 1 WHERE user_id = ?",
                (user_id,),
            )

    def get_stats(self, user_id: int) -> dict[str, int]:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT hugs, pets, smashes FROM user_stats WHERE user_id = ?",
                (user_id,),
            ).fetchone()
        if row is None:
            return dict.fromkeys(self.ACTIONS, 0)
        return dict(zip(self.ACTIONS, row))

    def get_leaderboard(self, limit: int = 10) -> list[tuple[int, int]]:
        if limit < 1:
            raise ValueError("La limite doit être positive.")
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT user_id, hugs + pets AS affection
                FROM user_stats
                WHERE hugs + pets > 0
                ORDER BY affection DESC, user_id ASC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [(int(user_id), int(affection)) for user_id, affection in rows]
