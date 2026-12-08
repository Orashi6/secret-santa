from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from typing import List

from aiogram.exceptions import (
    TelegramBadRequest,
    TelegramForbiddenError,
    TelegramRetryAfter,
)
from aiogram.methods import CopyMessage

from bot.config import parse_admin_ids
from bot.database import Database
from bot.draw import generate_assignments
from bot.handlers.admin import run_broadcast


class _FakeBroadcastBot:
    def __init__(self) -> None:
        self.delivered: List[int] = []
        self._retried_300 = False

    async def copy_message(self, chat_id: int, from_chat_id: int, message_id: int) -> None:
        method = CopyMessage(chat_id=chat_id, from_chat_id=from_chat_id, message_id=message_id)
        if chat_id == 200:
            raise TelegramForbiddenError(method=method, message="Forbidden: bot was blocked by the user")
        if chat_id == 300 and not self._retried_300:
            self._retried_300 = True
            raise TelegramRetryAfter(method=method, message="Too Many Requests", retry_after=0)
        if chat_id == 400:
            raise TelegramBadRequest(method=method, message="Bad Request: chat not found")
        if chat_id == 500:
            raise TelegramBadRequest(method=method, message="Bad Request: message to copy not found")
        self.delivered.append(chat_id)


class TestAdminAndBroadcast(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.db = Database(Path(self._tmpdir.name) / "admin_test.db")
        await self.db.init()

    async def asyncTearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_parse_admin_ids(self) -> None:
        self.assertEqual(parse_admin_ids(""), frozenset())
        self.assertEqual(parse_admin_ids("123456"), frozenset({123456}))
        self.assertEqual(
            parse_admin_ids(" 111, 222 ; abc , 333 "),
            frozenset({111, 222, 333}),
        )

    async def test_admin_stats_and_audiences(self) -> None:
        await self.db.upsert_user(1, "u1", "User One", "uz")
        await self.db.upsert_user(2, "u2", "User Two", "ru")
        await self.db.upsert_user(3, "u3", "User Three", "en")
        await self.db.upsert_user(4, "", "User Four", "uz")

        g1 = await self.db.create_game("Open Game", "", "", 1, "U1", "")
        await self.db.add_participant(g1.id, 2, "U2", "")

        g2 = await self.db.create_game("Started Game", "", "", 2, "U2", "")
        await self.db.add_participant(g2.id, 3, "U3", "")
        await self.db.save_draw(g2.id, generate_assignments([2, 3]))
        await self.db.log_anon_message(g2.id, 2, 3, "santa_to_recipient", "Hi!")

        g3 = await self.db.create_game("Finished Game", "", "", 4, "U4", "")
        await self.db.finish_game(g3.id)

        stats = await self.db.get_stats()
        self.assertEqual(stats.total_users, 4)
        self.assertEqual(stats.users_by_lang, {"uz": 2, "ru": 1, "en": 1})
        self.assertEqual(stats.total_games, 3)
        self.assertEqual(stats.open_games, 1)
        self.assertEqual(stats.started_games, 1)
        self.assertEqual(stats.finished_games, 1)
        self.assertEqual(stats.total_participants, 5)
        self.assertEqual(stats.total_anon_messages, 1)

        self.assertEqual(await self.db.get_all_user_ids(), [1, 2, 3, 4])
        self.assertEqual(await self.db.get_all_user_ids(lang="uz"), [1, 4])
        self.assertEqual(await self.db.get_all_user_ids(lang="ru"), [2])
        self.assertEqual(await self.db.get_active_game_user_ids(), [1, 2, 3])

        recent_games = await self.db.get_recent_games(limit=10)
        self.assertEqual(len(recent_games), 3)
        self.assertEqual(recent_games[0][0].title, "Finished Game")
        self.assertEqual(recent_games[0][1], 1)

        recent_users = await self.db.get_recent_users(limit=10)
        self.assertEqual(len(recent_users), 4)

    async def test_run_broadcast_delivery_and_error_handling(self) -> None:
        bot = _FakeBroadcastBot()
        result = await run_broadcast(
            bot=bot,  # type: ignore[arg-type]
            from_chat_id=999,
            message_id=42,
            target_user_ids=[100, 200, 300, 400, 500],
            delay_seconds=0,
        )
        self.assertEqual(result.total, 5)
        self.assertEqual(result.sent, 2)  # 100 + retried 300
        self.assertEqual(result.blocked, 2)  # 200 forbidden + 400 chat not found
        self.assertEqual(result.failed, 1)  # 500 other bad request
        self.assertEqual(bot.delivered, [100, 300])


if __name__ == "__main__":
    unittest.main()
