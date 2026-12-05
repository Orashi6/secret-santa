from __future__ import annotations

import tempfile
import unittest
from datetime import timedelta
from pathlib import Path
from typing import List, Tuple

from bot.database import Database
from bot.draw import generate_assignments
from bot.handlers.common import today_in_tz
from bot.scheduler import check_and_send_reminders


class _FakeBot:
    def __init__(self) -> None:
        self.sent: List[Tuple[int, str]] = []

    async def send_message(self, chat_id: int, text: str, reply_markup=None) -> None:
        self.sent.append((chat_id, text))


class TestReminders(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.db = Database(Path(self._tmpdir.name) / "reminders.db")
        await self.db.init()

    async def asyncTearDown(self) -> None:
        self._tmpdir.cleanup()

    async def test_sends_3d_and_1d_reminders_once(self) -> None:
        tz = "Asia/Tashkent"
        today = today_in_tz(tz)
        in_3_days = (today + timedelta(days=3)).isoformat()
        in_1_day = (today + timedelta(days=1)).isoformat()

        g3 = await self.db.create_game("Game 3d", "", in_3_days, 1, "A", "")
        await self.db.add_participant(g3.id, 2, "B", "")
        await self.db.save_draw(g3.id, generate_assignments([1, 2]))

        g1 = await self.db.create_game("Game 1d", "", in_1_day, 3, "C", "")
        await self.db.add_participant(g1.id, 4, "D", "")
        await self.db.save_draw(g1.id, generate_assignments([3, 4]))
        await self.db.toggle_gift_ready(g1.id, 3)

        bot = _FakeBot()
        sent_first = await check_and_send_reminders(bot, self.db, tz)  # type: ignore[arg-type]
        self.assertEqual(sent_first, 4)
        self.assertEqual({uid for uid, _ in bot.sent}, {1, 2, 3, 4})

        # Second check should send nothing (idempotent)
        sent_second = await check_and_send_reminders(bot, self.db, tz)  # type: ignore[arg-type]
        self.assertEqual(sent_second, 0)


if __name__ == "__main__":
    unittest.main()
