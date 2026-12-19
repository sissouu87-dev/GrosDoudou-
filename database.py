import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


class Database:
    ACTIONS = ("hugs", "pets", "smashes")
    STAT_FIELDS = ACTIONS + ("hunger", "xp")
    FOOD_REWARD = (10, 5)
    MEMBER_REWARD = (50, 25)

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
                    smashes INTEGER NOT NULL DEFAULT 0,
                    hunger INTEGER NOT NULL DEFAULT 0,
                    xp INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            columns = {
                row[1] for row in connection.execute("PRAGMA table_info(user_stats)")
            }
            for column in ("hunger", "xp"):
                if column not in columns:
                    connection.execute(
                        f"ALTER TABLE user_stats ADD COLUMN {column} "
                        "INTEGER NOT NULL DEFAULT 0"
                    )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS feedings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    kind TEXT NOT NULL CHECK (kind IN ('food', 'member')),
                    target_name TEXT NOT NULL,
                    target_user_id INTEGER,
                    hunger_gained INTEGER NOT NULL,
                    xp_gained INTEGER NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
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
                "SELECT hugs, pets, smashes, hunger, xp FROM user_stats WHERE user_id = ?",
                (user_id,),
            ).fetchone()
        if row is None:
            return dict.fromkeys(self.STAT_FIELDS, 0)
        return dict(zip(self.STAT_FIELDS, row))

    def nourish(
        self,
        user_id: int,
        *,
        food: str | None = None,
        member_id: int | None = None,
        member_name: str | None = None,
    ) -> tuple[int, int]:
        if (food is None) == (member_id is None):
            raise ValueError("Choisissez exactement une nourriture ou un membre.")

        if food is not None:
            target_name = food.strip()
            if not target_name:
                raise ValueError("Le nom de la nourriture ne peut pas être vide.")
            kind = "food"
            target_user_id = None
            hunger_gained, xp_gained = self.FOOD_REWARD
        else:
            target_name = (member_name or "").strip()
            if not target_name:
                raise ValueError("Le nom du membre ne peut pas être vide.")
            kind = "member"
            target_user_id = member_id
            hunger_gained, xp_gained = self.MEMBER_REWARD

        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO user_stats (user_id, hunger, xp)
                VALUES (?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    hunger = hunger + excluded.hunger,
                    xp = xp + excluded.xp
                """,
                (user_id, hunger_gained, xp_gained),
            )
            connection.execute(
                """
                INSERT INTO feedings (
                    user_id, kind, target_name, target_user_id,
                    hunger_gained, xp_gained
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    kind,
                    target_name,
                    target_user_id,
                    hunger_gained,
                    xp_gained,
                ),
            )
        return hunger_gained, xp_gained

    BASE_WEIGHT_KG = 20.0

    def get_weight(self) -> float:
        """Poids de GrosDoudou : 20 kg + 0,1 kg par point de faim donné (tous membres)."""
        with self._connect() as connection:
            (total,) = connection.execute(
                "SELECT COALESCE(SUM(hunger_gained), 0) FROM feedings"
            ).fetchone()
        return round(self.BASE_WEIGHT_KG + int(total) / 100, 2)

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
