from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import aiosqlite

from bot.draw import generate_game_code

logger = logging.getLogger(__name__)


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
    wishlist_photo_id: str
    recipient_user_id: Optional[int]
    gift_ready: bool
    joined_at: str


@dataclass(frozen=True)
class BotStats:
    total_users: int
    total_games: int
    open_games: int
    started_games: int
    finished_games: int
    total_participants: int
    total_anon_messages: int
    users_by_lang: Dict[str, int]


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def convert_placeholders(sql: str) -> str:
    """Convert SQLite '?' placeholders to PostgreSQL '$1, $2, ...' placeholders."""
    parts = sql.split("?")
    if len(parts) == 1:
        return sql
    out: List[str] = [parts[0]]
    for idx, part in enumerate(parts[1:], start=1):
        out.append(f"${idx}")
        out.append(part)
    return "".join(out)


def normalize_postgres_dsn(raw_url: str) -> Tuple[str, Optional[str]]:
    """
    Normalize a Neon / PostgreSQL URL for asyncpg:
    - Converts postgres:// -> postgresql://
    - Removes unsupported query params like channel_binding=require
    - Enables SSL ('require') for sslmode=require or *.neon.tech hosts
    """
    url = raw_url.strip()
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://") :]

    split = urlsplit(url)
    query_pairs = parse_qsl(split.query, keep_blank_values=True)

    ssl_mode: Optional[str] = None
    filtered_pairs: List[Tuple[str, str]] = []
    for k, v in query_pairs:
        key_lower = k.lower()
        if key_lower == "sslmode":
            ssl_mode = v.lower()
        elif key_lower == "channel_binding":
            # asyncpg does not accept channel_binding as a URL query option
            continue
        else:
            filtered_pairs.append((k, v))

    hostname = (split.hostname or "").lower()
    ssl_arg: Optional[str] = None
    if ssl_mode in ("require", "verify-ca", "verify-full", "prefer"):
        ssl_arg = "require"
    elif ssl_mode != "disable" and hostname.endswith(".neon.tech"):
        ssl_arg = "require"

    clean_query = urlencode(filtered_pairs)
    clean_dsn = urlunsplit(
        (split.scheme, split.netloc, split.path, clean_query, split.fragment)
    )
    return clean_dsn, ssl_arg


class Database:
    def __init__(self, db_path: Path, database_url: str = "") -> None:
        self.db_path = Path(db_path)
        self.database_url = database_url.strip()
        self.is_postgres = bool(self.database_url)
        self._pool: Any = None

    async def init(self) -> None:
        if self.is_postgres:
            await self._init_postgres()
        else:
            await self._init_sqlite()

    async def close(self) -> None:
        if self._pool is not None:
            await self._pool.close()
            self._pool = None

    async def _init_sqlite(self) -> None:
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
                    wishlist_photo_id TEXT NOT NULL DEFAULT '',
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
            cur = await db.execute("PRAGMA table_info(participants)")
            cols = {str(r[1]) for r in await cur.fetchall()}
            if "wishlist_photo_id" not in cols:
                await db.execute(
                    "ALTER TABLE participants ADD COLUMN wishlist_photo_id TEXT NOT NULL DEFAULT ''"
                )
            await db.commit()
        logger.info("Using SQLite database at %s", self.db_path)

    async def _init_postgres(self) -> None:
        import asyncpg

        clean_dsn, ssl_arg = normalize_postgres_dsn(self.database_url)
        # statement_cache_size=0 ensures compatibility with Neon's PgBouncer pooler
        self._pool = await asyncpg.create_pool(
            dsn=clean_dsn,
            ssl=ssl_arg,
            min_size=0,
            max_size=5,
            max_inactive_connection_lifetime=180.0,
            command_timeout=30.0,
            statement_cache_size=0,
        )

        ddl_statements = [
            """
            CREATE TABLE IF NOT EXISTS users (
                telegram_id BIGINT PRIMARY KEY,
                username TEXT DEFAULT '',
                full_name TEXT DEFAULT '',
                lang TEXT NOT NULL DEFAULT 'uz',
                created_at TEXT NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS games (
                id BIGSERIAL PRIMARY KEY,
                code TEXT NOT NULL UNIQUE,
                title TEXT NOT NULL,
                budget TEXT NOT NULL DEFAULT '',
                exchange_date TEXT NOT NULL DEFAULT '',
                creator_id BIGINT NOT NULL,
                status TEXT NOT NULL DEFAULT 'open',
                reminded_3d INTEGER NOT NULL DEFAULT 0,
                reminded_1d INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS participants (
                id BIGSERIAL PRIMARY KEY,
                game_id BIGINT NOT NULL REFERENCES games(id) ON DELETE CASCADE,
                user_id BIGINT NOT NULL,
                display_name TEXT NOT NULL,
                wishlist TEXT NOT NULL DEFAULT '',
                wishlist_photo_id TEXT NOT NULL DEFAULT '',
                recipient_user_id BIGINT DEFAULT NULL,
                gift_ready INTEGER NOT NULL DEFAULT 0,
                joined_at TEXT NOT NULL,
                UNIQUE(game_id, user_id)
            )
            """,
            "ALTER TABLE participants ADD COLUMN IF NOT EXISTS wishlist_photo_id TEXT NOT NULL DEFAULT ''",
            """
            CREATE TABLE IF NOT EXISTS anon_messages (
                id BIGSERIAL PRIMARY KEY,
                game_id BIGINT NOT NULL REFERENCES games(id) ON DELETE CASCADE,
                sender_user_id BIGINT NOT NULL,
                receiver_user_id BIGINT NOT NULL,
                direction TEXT NOT NULL,
                text TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """,
            "CREATE INDEX IF NOT EXISTS idx_participants_game ON participants(game_id)",
            "CREATE INDEX IF NOT EXISTS idx_participants_user ON participants(user_id)",
            "CREATE INDEX IF NOT EXISTS idx_games_status ON games(status)",
        ]

        async with self._pool.acquire() as conn:
            for stmt in ddl_statements:
                await conn.execute(stmt)
        logger.info("Connected to PostgreSQL (Neon) database")

    # ---------- Internal Query Helpers ----------

    async def _execute(self, sql: str, params: Sequence[Any] = ()) -> None:
        if self.is_postgres:
            assert self._pool is not None
            async with self._pool.acquire() as conn:
                await conn.execute(convert_placeholders(sql), *params)
            return

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("PRAGMA foreign_keys = ON;")
            await db.execute(sql, params)
            await db.commit()

    async def _fetchone(
        self, sql: str, params: Sequence[Any] = ()
    ) -> Optional[Mapping[str, Any]]:
        if self.is_postgres:
            assert self._pool is not None
            async with self._pool.acquire() as conn:
                row = await conn.fetchrow(convert_placeholders(sql), *params)
                return dict(row) if row is not None else None

        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute(sql, params)
            row = await cur.fetchone()
            return dict(row) if row is not None else None

    async def _fetchall(
        self, sql: str, params: Sequence[Any] = ()
    ) -> List[Mapping[str, Any]]:
        if self.is_postgres:
            assert self._pool is not None
            async with self._pool.acquire() as conn:
                rows = await conn.fetch(convert_placeholders(sql), *params)
                return [dict(r) for r in rows]

        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute(sql, params)
            rows = await cur.fetchall()
            return [dict(r) for r in rows]

    # ---------- Row Mappers ----------

    @staticmethod
    def _row_to_game(row: Mapping[str, Any]) -> Game:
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
    def _row_to_participant(row: Mapping[str, Any]) -> Participant:
        return Participant(
            id=int(row["id"]),
            game_id=int(row["game_id"]),
            user_id=int(row["user_id"]),
            display_name=str(row["display_name"]),
            wishlist=str(row["wishlist"]),
            wishlist_photo_id=str(row.get("wishlist_photo_id") or ""),
            recipient_user_id=(
                int(row["recipient_user_id"])
                if row["recipient_user_id"] is not None
                else None
            ),
            gift_ready=bool(row["gift_ready"]),
            joined_at=str(row["joined_at"]),
        )

    # ---------- Users & Language ----------

    async def upsert_user(
        self,
        telegram_id: int,
        username: Optional[str],
        full_name: str,
        default_lang: str = "uz",
    ) -> str:
        row = await self._fetchone(
            "SELECT lang FROM users WHERE telegram_id = ?",
            (telegram_id,),
        )
        if row is None:
            await self._execute(
                """
                INSERT INTO users (telegram_id, username, full_name, lang, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (telegram_id, username or "", full_name, default_lang, _utc_now_iso()),
            )
            return default_lang

        await self._execute(
            "UPDATE users SET username = ?, full_name = ? WHERE telegram_id = ?",
            (username or "", full_name, telegram_id),
        )
        return str(row["lang"])

    async def get_user_lang(self, telegram_id: int) -> str:
        row = await self._fetchone(
            "SELECT lang FROM users WHERE telegram_id = ?",
            (telegram_id,),
        )
        return str(row["lang"]) if row else "uz"

    async def set_user_lang(self, telegram_id: int, lang: str) -> None:
        await self._execute(
            """
            INSERT INTO users (telegram_id, username, full_name, lang, created_at)
            VALUES (?, '', '', ?, ?)
            ON CONFLICT(telegram_id) DO UPDATE SET lang = EXCLUDED.lang
            """,
            (telegram_id, lang, _utc_now_iso()),
        )

    # ---------- Games ----------

    async def create_game(
        self,
        title: str,
        budget: str,
        exchange_date: str,
        creator_id: int,
        creator_display_name: str,
        creator_wishlist: str,
        creator_wishlist_photo_id: str = "",
    ) -> Game:
        now = _utc_now_iso()

        if self.is_postgres:
            assert self._pool is not None
            async with self._pool.acquire() as conn:
                async with conn.transaction():
                    code = ""
                    for _ in range(20):
                        candidate = generate_game_code()
                        exists = await conn.fetchval(
                            "SELECT 1 FROM games WHERE code = $1",
                            candidate,
                        )
                        if exists is None:
                            code = candidate
                            break
                    if not code:
                        raise RuntimeError("Could not generate a unique game code.")

                    game_row = await conn.fetchrow(
                        """
                        INSERT INTO games (code, title, budget, exchange_date, creator_id, status, created_at)
                        VALUES ($1, $2, $3, $4, $5, 'open', $6)
                        RETURNING *
                        """,
                        code,
                        title,
                        budget,
                        exchange_date,
                        creator_id,
                        now,
                    )
                    assert game_row is not None
                    game_id = int(game_row["id"])

                    await conn.execute(
                        """
                        INSERT INTO participants (
                            game_id, user_id, display_name, wishlist, wishlist_photo_id, joined_at
                        )
                        VALUES ($1, $2, $3, $4, $5, $6)
                        """,
                        game_id,
                        creator_id,
                        creator_display_name,
                        creator_wishlist,
                        creator_wishlist_photo_id,
                        now,
                    )
                    return self._row_to_game(dict(game_row))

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
                INSERT INTO participants (
                    game_id, user_id, display_name, wishlist, wishlist_photo_id, joined_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    game_id,
                    creator_id,
                    creator_display_name,
                    creator_wishlist,
                    creator_wishlist_photo_id,
                    now,
                ),
            )
            await db.commit()

            cur = await db.execute("SELECT * FROM games WHERE id = ?", (game_id,))
            row = await cur.fetchone()
            assert row is not None
            return self._row_to_game(dict(row))

    async def get_game_by_id(self, game_id: int) -> Optional[Game]:
        row = await self._fetchone("SELECT * FROM games WHERE id = ?", (game_id,))
        return self._row_to_game(row) if row else None

    async def get_game_by_code(self, code: str) -> Optional[Game]:
        row = await self._fetchone(
            "SELECT * FROM games WHERE UPPER(code) = UPPER(?)",
            (code.strip(),),
        )
        return self._row_to_game(row) if row else None

    async def get_user_games(self, user_id: int) -> List[Game]:
        rows = await self._fetchall(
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
        return [self._row_to_game(row) for row in rows]

    async def delete_game(self, game_id: int) -> None:
        await self._execute("DELETE FROM games WHERE id = ?", (game_id,))

    async def finish_game(self, game_id: int) -> None:
        await self._execute(
            "UPDATE games SET status = 'finished' WHERE id = ?",
            (game_id,),
        )

    # ---------- Participants ----------

    async def add_participant(
        self,
        game_id: int,
        user_id: int,
        display_name: str,
        wishlist: str,
        wishlist_photo_id: str = "",
    ) -> Participant:
        now = _utc_now_iso()
        await self._execute(
            """
            INSERT INTO participants (
                game_id, user_id, display_name, wishlist, wishlist_photo_id, joined_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (game_id, user_id, display_name, wishlist, wishlist_photo_id, now),
        )
        participant = await self.get_participant(game_id, user_id)
        assert participant is not None
        return participant

    async def get_participant(self, game_id: int, user_id: int) -> Optional[Participant]:
        row = await self._fetchone(
            "SELECT * FROM participants WHERE game_id = ? AND user_id = ?",
            (game_id, user_id),
        )
        return self._row_to_participant(row) if row else None

    async def get_participants(self, game_id: int) -> List[Participant]:
        rows = await self._fetchall(
            "SELECT * FROM participants WHERE game_id = ? ORDER BY id ASC",
            (game_id,),
        )
        return [self._row_to_participant(row) for row in rows]

    async def remove_participant(self, game_id: int, user_id: int) -> None:
        await self._execute(
            "DELETE FROM participants WHERE game_id = ? AND user_id = ?",
            (game_id, user_id),
        )

    async def update_participant_profile(
        self,
        game_id: int,
        user_id: int,
        display_name: Optional[str] = None,
        wishlist: Optional[str] = None,
        wishlist_photo_id: Optional[str] = None,
    ) -> Optional[Participant]:
        set_clauses: List[str] = []
        params: List[Any] = []
        if display_name is not None:
            set_clauses.append("display_name = ?")
            params.append(display_name)
        if wishlist is not None:
            set_clauses.append("wishlist = ?")
            params.append(wishlist)
        if wishlist_photo_id is not None:
            set_clauses.append("wishlist_photo_id = ?")
            params.append(wishlist_photo_id)

        if set_clauses:
            params.extend([game_id, user_id])
            await self._execute(
                f"UPDATE participants SET {', '.join(set_clauses)} WHERE game_id = ? AND user_id = ?",
                params,
            )
        return await self.get_participant(game_id, user_id)

    async def toggle_gift_ready(self, game_id: int, user_id: int) -> Optional[bool]:
        row = await self._fetchone(
            "SELECT gift_ready FROM participants WHERE game_id = ? AND user_id = ?",
            (game_id, user_id),
        )
        if row is None:
            return None
        new_value = 0 if int(row["gift_ready"]) else 1
        await self._execute(
            "UPDATE participants SET gift_ready = ? WHERE game_id = ? AND user_id = ?",
            (new_value, game_id, user_id),
        )
        return bool(new_value)

    # ---------- Draw & Pairings ----------

    async def save_draw(self, game_id: int, assignments: Dict[int, int]) -> bool:
        """
        Atomically save Secret Santa assignments and mark game as 'started'.
        Returns False if the game is no longer open.
        """
        if self.is_postgres:
            assert self._pool is not None
            async with self._pool.acquire() as conn:
                async with conn.transaction():
                    status = await conn.fetchval(
                        "SELECT status FROM games WHERE id = $1 FOR UPDATE",
                        game_id,
                    )
                    if status is None or str(status) != "open":
                        return False

                    for santa_id, recipient_id in assignments.items():
                        await conn.execute(
                            """
                            UPDATE participants
                            SET recipient_user_id = $1
                            WHERE game_id = $2 AND user_id = $3
                            """,
                            recipient_id,
                            game_id,
                            santa_id,
                        )
                    await conn.execute(
                        "UPDATE games SET status = 'started' WHERE id = $1",
                        game_id,
                    )
                    return True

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
        row = await self._fetchone(
            """
            SELECT r.*
            FROM participants s
            INNER JOIN participants r
                ON r.game_id = s.game_id AND r.user_id = s.recipient_user_id
            WHERE s.game_id = ? AND s.user_id = ?
            """,
            (game_id, santa_user_id),
        )
        return self._row_to_participant(row) if row else None

    async def get_santa_for_recipient(
        self, game_id: int, recipient_user_id: int
    ) -> Optional[Participant]:
        row = await self._fetchone(
            """
            SELECT *
            FROM participants
            WHERE game_id = ? AND recipient_user_id = ?
            """,
            (game_id, recipient_user_id),
        )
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
        await self._execute(
            """
            INSERT INTO anon_messages (
                game_id, sender_user_id, receiver_user_id, direction, text, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (game_id, sender_user_id, receiver_user_id, direction, text, _utc_now_iso()),
        )

    # ---------- Reminders ----------

    async def get_active_games_with_date(self) -> List[Game]:
        rows = await self._fetchall(
            """
            SELECT *
            FROM games
            WHERE status = 'started'
              AND exchange_date != ''
              AND (reminded_3d = 0 OR reminded_1d = 0)
            """
        )
        return [self._row_to_game(row) for row in rows]

    async def mark_reminded(self, game_id: int, days_before: int) -> None:
        column = "reminded_3d" if days_before == 3 else "reminded_1d"
        await self._execute(
            f"UPDATE games SET {column} = 1 WHERE id = ?",
            (game_id,),
        )

    # ---------- Admin & Broadcast Queries ----------

    async def get_stats(self) -> BotStats:
        users_row = await self._fetchone("SELECT COUNT(*) AS cnt FROM users")
        participants_row = await self._fetchone("SELECT COUNT(*) AS cnt FROM participants")
        anon_row = await self._fetchone("SELECT COUNT(*) AS cnt FROM anon_messages")
        game_rows = await self._fetchall(
            "SELECT status, COUNT(*) AS cnt FROM games GROUP BY status"
        )
        lang_rows = await self._fetchall(
            "SELECT lang, COUNT(*) AS cnt FROM users GROUP BY lang"
        )

        status_counts: Dict[str, int] = {
            str(r["status"]): int(r["cnt"]) for r in game_rows
        }
        users_by_lang: Dict[str, int] = {
            str(r["lang"]): int(r["cnt"]) for r in lang_rows
        }
        open_games = status_counts.get("open", 0)
        started_games = status_counts.get("started", 0)
        finished_games = status_counts.get("finished", 0)

        return BotStats(
            total_users=int(users_row["cnt"]) if users_row else 0,
            total_games=open_games + started_games + finished_games,
            open_games=open_games,
            started_games=started_games,
            finished_games=finished_games,
            total_participants=int(participants_row["cnt"]) if participants_row else 0,
            total_anon_messages=int(anon_row["cnt"]) if anon_row else 0,
            users_by_lang=users_by_lang,
        )

    async def get_all_user_ids(self, lang: Optional[str] = None) -> List[int]:
        if lang:
            rows = await self._fetchall(
                "SELECT telegram_id FROM users WHERE lang = ? ORDER BY telegram_id ASC",
                (lang,),
            )
        else:
            rows = await self._fetchall(
                "SELECT telegram_id FROM users ORDER BY telegram_id ASC"
            )
        return [int(r["telegram_id"]) for r in rows]

    async def get_active_game_user_ids(self) -> List[int]:
        rows = await self._fetchall(
            """
            SELECT DISTINCT p.user_id
            FROM participants p
            INNER JOIN games g ON g.id = p.game_id
            WHERE g.status IN ('open', 'started')
            ORDER BY p.user_id ASC
            """
        )
        return [int(r["user_id"]) for r in rows]

    async def get_recent_games(self, limit: int = 10) -> List[Tuple[Game, int]]:
        rows = await self._fetchall(
            """
            SELECT g.*, COUNT(p.id) AS participant_count
            FROM games g
            LEFT JOIN participants p ON p.game_id = g.id
            GROUP BY g.id
            ORDER BY g.id DESC
            LIMIT ?
            """,
            (limit,),
        )
        return [(self._row_to_game(row), int(row["participant_count"])) for row in rows]

    async def get_recent_users(self, limit: int = 15) -> List[Dict[str, Any]]:
        rows = await self._fetchall(
            """
            SELECT telegram_id, username, full_name, lang, created_at
            FROM users
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,),
        )
        return [dict(r) for r in rows]
