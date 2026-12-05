from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import aiosqlite

from bot.draw import generate_game_code


@dataclass(frozen=True)
class Game:
    id: int
    code: str
    title: str
    budget: str
    exchange_date: str  # ISO YYYY-MM-DD or empty string
    creator_id: int
    status: str  # 'open' | 'started' | 'finished'
    reminded_3d: bool
    reminded_1d: bool
    created_at: str


@dataclass(frozen=True)
class Participant:
    id: int
    game_id: int
    user_id: int
    display_name: str
    wishlist: str
    recipient_user_id: Optional[int]
    gift_ready: bool
    joined_at: str


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Database:
    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)

    async def init(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("PRAGMA foreign_keys = ON;")
            await db.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    telegram_id INTEGER PRIMARY KEY,
                    username TEXT DEFAULT '',
                    full_name TEXT DEFAULT '',
                    lang TEXT NOT NULL DEFAULT 'uz',
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS games (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    code TEXT NOT NULL UNIQUE,
                    title TEXT NOT NULL,
                    budget TEXT NOT NULL DEFAULT '',
                    exchange_date TEXT NOT NULL DEFAULT '',
                    creator_id INTEGER NOT NULL,
                    status TEXT NOT NULL DEFAULT 'open',
                    reminded_3d INTEGER NOT NULL DEFAULT 0,
                    reminded_1d INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS participants (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    game_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    display_name TEXT NOT NULL,
                    wishlist TEXT NOT NULL DEFAULT '',
                    recipient_user_id INTEGER DEFAULT NULL,
                    gift_ready INTEGER NOT NULL DEFAULT 0,
                    joined_at TEXT NOT NULL,
                    UNIQUE(game_id, user_id),
                    FOREIGN KEY (game_id) REFERENCES games(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS anon_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    game_id INTEGER NOT NULL,
                    sender_user_id INTEGER NOT NULL,
                    receiver_user_id INTEGER NOT NULL,
                    direction TEXT NOT NULL,
                    text TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (game_id) REFERENCES games(id) ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_participants_game ON participants(game_id);
                CREATE INDEX IF NOT EXISTS idx_participants_user ON participants(user_id);
                CREATE INDEX IF NOT EXISTS idx_games_status ON games(status);
                """
            )
            await db.commit()

    # ---------- Users & Language ----------

    async def upsert_user(
        self,
        telegram_id: int,
        username: Optional[str],
        full_name: str,
        default_lang: str = "uz",
    ) -> str:
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT lang FROM users WHERE telegram_id = ?",
                (telegram_id,),
            )
            row = await cursor.fetchone()
            if row is None:
                await db.execute(
                    """
                    INSERT INTO users (telegram_id, username, full_name, lang, created_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (telegram_id, username or "", full_name, default_lang, _utc_now_iso()),
                )
                await db.commit()
                return default_lang
            await db.execute(
                "UPDATE users SET username = ?, full_name = ? WHERE telegram_id = ?",
                (username or "", full_name, telegram_id),
            )
            await db.commit()
            return str(row[0])

    async def get_user_lang(self, telegram_id: int) -> str:
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT lang FROM users WHERE telegram_id = ?",
                (telegram_id,),
            )
            row = await cursor.fetchone()
            return str(row[0]) if row else "uz"

    async def set_user_lang(self, telegram_id: int, lang: str) -> None:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                INSERT INTO users (telegram_id, username, full_name, lang, created_at)
                VALUES (?, '', '', ?, ?)
                ON CONFLICT(telegram_id) DO UPDATE SET lang = excluded.lang
                """,
                (telegram_id, lang, _utc_now_iso()),
            )
            await db.commit()

    # ---------- Games ----------

    @staticmethod
    def _row_to_game(row: aiosqlite.Row) -> Game:
        return Game(
            id=int(row["id"]),
            code=str(row["code"]),
            title=str(row["title"]),
            budget=str(row["budget"]),
            exchange_date=str(row["exchange_date"]),
            creator_id=int(row["creator_id"]),
            status=str(row["status"]),
            reminded_3d=bool(row["reminded_3d"]),
            reminded_1d=bool(row["reminded_1d"]),
            created_at=str(row["created_at"]),
        )

    @staticmethod
    def _row_to_participant(row: aiosqlite.Row) -> Participant:
        return Participant(
            id=int(row["id"]),
            game_id=int(row["game_id"]),
            user_id=int(row["user_id"]),
            display_name=str(row["display_name"]),
            wishlist=str(row["wishlist"]),
            recipient_user_id=(
                int(row["recipient_user_id"])
                if row["recipient_user_id"] is not None
                else None
            ),
            gift_ready=bool(row["gift_ready"]),
            joined_at=str(row["joined_at"]),
        )

    async def create_game(
        self,
        title: str,
        budget: str,
        exchange_date: str,
        creator_id: int,
        creator_display_name: str,
        creator_wishlist: str,
    ) -> Game:
        now = _utc_now_iso()
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            await db.execute("PRAGMA foreign_keys = ON;")

            code = ""
            for _ in range(20):
                candidate = generate_game_code()
                cur = await db.execute("SELECT 1 FROM games WHERE code = ?", (candidate,))
                if await cur.fetchone() is None:
                    code = candidate
                    break
            if not code:
                raise RuntimeError("Could not generate a unique game code.")

            cur = await db.execute(
                """
                INSERT INTO games (code, title, budget, exchange_date, creator_id, status, created_at)
                VALUES (?, ?, ?, ?, ?, 'open', ?)
                """,
                (code, title, budget, exchange_date, creator_id, now),
            )
            game_id = int(cur.lastrowid)

            await db.execute(
                """
                INSERT INTO participants (game_id, user_id, display_name, wishlist, joined_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (game_id, creator_id, creator_display_name, creator_wishlist, now),
            )
            await db.commit()

            cur = await db.execute("SELECT * FROM games WHERE id = ?", (game_id,))
            row = await cur.fetchone()
            assert row is not None
            return self._row_to_game(row)

    async def get_game_by_id(self, game_id: int) -> Optional[Game]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute("SELECT * FROM games WHERE id = ?", (game_id,))
            row = await cur.fetchone()
            return self._row_to_game(row) if row else None

    async def get_game_by_code(self, code: str) -> Optional[Game]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute(
                "SELECT * FROM games WHERE UPPER(code) = UPPER(?)",
                (code.strip(),),
            )
            row = await cur.fetchone()
            return self._row_to_game(row) if row else None

    async def get_user_games(self, user_id: int) -> List[Game]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute(
                """
                SELECT g.*
                FROM games g
                INNER JOIN participants p ON p.game_id = g.id
                WHERE p.user_id = ?
                ORDER BY
                    CASE g.status WHEN 'started' THEN 0 WHEN 'open' THEN 1 ELSE 2 END,
                    g.id DESC
                """,
                (user_id,),
            )
            rows = await cur.fetchall()
            return [self._row_to_game(row) for row in rows]

    async def delete_game(self, game_id: int) -> None:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("PRAGMA foreign_keys = ON;")
            await db.execute("DELETE FROM games WHERE id = ?", (game_id,))
            await db.commit()

    async def finish_game(self, game_id: int) -> None:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "UPDATE games SET status = 'finished' WHERE id = ?",
                (game_id,),
            )
            await db.commit()

    # ---------- Participants ----------

    async def add_participant(
        self,
        game_id: int,
        user_id: int,
        display_name: str,
        wishlist: str,
    ) -> Participant:
        now = _utc_now_iso()
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            await db.execute("PRAGMA foreign_keys = ON;")
            await db.execute(
                """
                INSERT INTO participants (game_id, user_id, display_name, wishlist, joined_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (game_id, user_id, display_name, wishlist, now),
            )
            await db.commit()
            cur = await db.execute(
                "SELECT * FROM participants WHERE game_id = ? AND user_id = ?",
                (game_id, user_id),
            )
            row = await cur.fetchone()
            assert row is not None
            return self._row_to_participant(row)

    async def get_participant(self, game_id: int, user_id: int) -> Optional[Participant]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute(
                "SELECT * FROM participants WHERE game_id = ? AND user_id = ?",
                (game_id, user_id),
            )
            row = await cur.fetchone()
            return self._row_to_participant(row) if row else None

    async def get_participants(self, game_id: int) -> List[Participant]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute(
                "SELECT * FROM participants WHERE game_id = ? ORDER BY id ASC",
                (game_id,),
            )
            rows = await cur.fetchall()
            return [self._row_to_participant(row) for row in rows]

    async def remove_participant(self, game_id: int, user_id: int) -> None:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "DELETE FROM participants WHERE game_id = ? AND user_id = ?",
                (game_id, user_id),
            )
            await db.commit()

    async def update_participant_profile(
        self,
        game_id: int,
        user_id: int,
        display_name: Optional[str] = None,
        wishlist: Optional[str] = None,
    ) -> Optional[Participant]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            if display_name is not None and wishlist is not None:
                await db.execute(
                    """
                    UPDATE participants
                    SET display_name = ?, wishlist = ?
                    WHERE game_id = ? AND user_id = ?
                    """,
                    (display_name, wishlist, game_id, user_id),
                )
            elif display_name is not None:
                await db.execute(
                    "UPDATE participants SET display_name = ? WHERE game_id = ? AND user_id = ?",
                    (display_name, game_id, user_id),
                )
            elif wishlist is not None:
                await db.execute(
                    "UPDATE participants SET wishlist = ? WHERE game_id = ? AND user_id = ?",
                    (wishlist, game_id, user_id),
                )
            await db.commit()
            cur = await db.execute(
                "SELECT * FROM participants WHERE game_id = ? AND user_id = ?",
                (game_id, user_id),
            )
            row = await cur.fetchone()
            return self._row_to_participant(row) if row else None

    async def toggle_gift_ready(self, game_id: int, user_id: int) -> Optional[bool]:
        async with aiosqlite.connect(self.db_path) as db:
            cur = await db.execute(
                "SELECT gift_ready FROM participants WHERE game_id = ? AND user_id = ?",
                (game_id, user_id),
            )
            row = await cur.fetchone()
            if row is None:
                return None
            new_value = 0 if int(row[0]) else 1
            await db.execute(
                "UPDATE participants SET gift_ready = ? WHERE game_id = ? AND user_id = ?",
                (new_value, game_id, user_id),
            )
            await db.commit()
            return bool(new_value)

    # ---------- Draw & Pairings ----------

    async def save_draw(self, game_id: int, assignments: Dict[int, int]) -> bool:
        """
        Atomically save Secret Santa assignments and mark game as 'started'.
        Returns False if the game is no longer open.
        """
        async with aiosqlite.connect(self.db_path) as db:
            cur = await db.execute(
                "SELECT status FROM games WHERE id = ?",
                (game_id,),
            )
            row = await cur.fetchone()
            if row is None or str(row[0]) != "open":
                return False

            for santa_id, recipient_id in assignments.items():
                await db.execute(
                    """
                    UPDATE participants
                    SET recipient_user_id = ?
                    WHERE game_id = ? AND user_id = ?
                    """,
                    (recipient_id, game_id, santa_id),
                )
            await db.execute(
                "UPDATE games SET status = 'started' WHERE id = ?",
                (game_id,),
            )
            await db.commit()
            return True

    async def get_recipient_for_santa(
        self, game_id: int, santa_user_id: int
    ) -> Optional[Participant]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute(
                """
                SELECT r.*
                FROM participants s
                INNER JOIN participants r
                    ON r.game_id = s.game_id AND r.user_id = s.recipient_user_id
                WHERE s.game_id = ? AND s.user_id = ?
                """,
                (game_id, santa_user_id),
            )
            row = await cur.fetchone()
            return self._row_to_participant(row) if row else None

    async def get_santa_for_recipient(
        self, game_id: int, recipient_user_id: int
    ) -> Optional[Participant]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute(
                """
                SELECT *
                FROM participants
                WHERE game_id = ? AND recipient_user_id = ?
                """,
                (game_id, recipient_user_id),
            )
            row = await cur.fetchone()
            return self._row_to_participant(row) if row else None

    async def get_all_pairings(self, game_id: int) -> List[Tuple[Participant, Participant]]:
        participants = await self.get_participants(game_id)
        by_user = {p.user_id: p for p in participants}
        pairs: List[Tuple[Participant, Participant]] = []
        for santa in participants:
            if santa.recipient_user_id is not None and santa.recipient_user_id in by_user:
                pairs.append((santa, by_user[santa.recipient_user_id]))
        return pairs

    # ---------- Anonymous Messages ----------

    async def log_anon_message(
        self,
        game_id: int,
        sender_user_id: int,
        receiver_user_id: int,
        direction: str,
        text: str,
    ) -> None:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                INSERT INTO anon_messages (
                    game_id, sender_user_id, receiver_user_id, direction, text, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (game_id, sender_user_id, receiver_user_id, direction, text, _utc_now_iso()),
            )
            await db.commit()

    # ---------- Reminders ----------

    async def get_active_games_with_date(self) -> List[Game]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute(
                """
                SELECT *
                FROM games
                WHERE status = 'started'
                  AND exchange_date != ''
                  AND (reminded_3d = 0 OR reminded_1d = 0)
                """
            )
            rows = await cur.fetchall()
            return [self._row_to_game(row) for row in rows]

    async def mark_reminded(self, game_id: int, days_before: int) -> None:
        column = "reminded_3d" if days_before == 3 else "reminded_1d"
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                f"UPDATE games SET {column} = 1 WHERE id = ?",
                (game_id,),
            )
            await db.commit()
