from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from bot.database import Database, convert_placeholders, normalize_postgres_dsn
from bot.draw import generate_assignments


class TestDatabase(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmpdir.name) / "test_santa.db"
        self.db = Database(self.db_path)
        await self.db.init()

    async def asyncTearDown(self) -> None:
        self._tmpdir.cleanup()

    async def test_full_game_lifecycle(self) -> None:
        # Upsert users & language
        lang = await self.db.upsert_user(1, "ali", "Ali Valiyev", "uz")
        self.assertEqual(lang, "uz")
        await self.db.set_user_lang(2, "ru")
        self.assertEqual(await self.db.get_user_lang(2), "ru")

        # Create game
        game = await self.db.create_game(
            title="Office 2027",
            budget="150 000 so'm",
            exchange_date="2026-12-31",
            creator_id=1,
            creator_display_name="Ali",
            creator_wishlist="Kitob",
        )
        self.assertEqual(game.status, "open")
        fetched = await self.db.get_game_by_code(game.code.lower())
        self.assertIsNotNone(fetched)
        assert fetched is not None
        self.assertEqual(fetched.id, game.id)

        # Join participants
        await self.db.add_participant(game.id, 2, "Madina", "Qahva")
        await self.db.add_participant(game.id, 3, "Jasur", "Chashka")
        participants = await self.db.get_participants(game.id)
        self.assertEqual(len(participants), 3)

        # Update wishlist & name
        updated = await self.db.update_participant_profile(
            game.id, 2, display_name="Madina K.", wishlist="Qahva va shokolad"
        )
        assert updated is not None
        self.assertEqual(updated.display_name, "Madina K.")
        self.assertEqual(updated.wishlist, "Qahva va shokolad")

        # Run draw
        assignments = generate_assignments([p.user_id for p in participants])
        saved = await self.db.save_draw(game.id, assignments)
        self.assertTrue(saved)
        # Second draw attempt must fail
        self.assertFalse(await self.db.save_draw(game.id, assignments))

        # Check recipient & santa lookups
        for santa_id, expected_recipient_id in assignments.items():
            rec = await self.db.get_recipient_for_santa(game.id, santa_id)
            assert rec is not None
            self.assertEqual(rec.user_id, expected_recipient_id)

            santa = await self.db.get_santa_for_recipient(game.id, expected_recipient_id)
            assert santa is not None
            self.assertEqual(santa.user_id, santa_id)

        # Toggle gift status
        self.assertTrue(await self.db.toggle_gift_ready(game.id, 1))
        self.assertFalse(await self.db.toggle_gift_ready(game.id, 1))
        self.assertTrue(await self.db.toggle_gift_ready(game.id, 1))

        # Log anonymous message
        rec_for_1 = await self.db.get_recipient_for_santa(game.id, 1)
        assert rec_for_1 is not None
        await self.db.log_anon_message(
            game.id, 1, rec_for_1.user_id, "santa_to_recipient", "Qaysi rang yoqadi?"
        )

        # Reminders query & marking
        active_with_date = await self.db.get_active_games_with_date()
        self.assertEqual(len(active_with_date), 1)
        await self.db.mark_reminded(game.id, 3)
        await self.db.mark_reminded(game.id, 1)
        self.assertEqual(await self.db.get_active_games_with_date(), [])

        # Pairings & finish
        pairings = await self.db.get_all_pairings(game.id)
        self.assertEqual(len(pairings), 3)
        await self.db.finish_game(game.id)
        finished_game = await self.db.get_game_by_id(game.id)
        assert finished_game is not None
        self.assertEqual(finished_game.status, "finished")

    async def test_leave_and_delete_game(self) -> None:
        game = await self.db.create_game(
            title="Test Delete",
            budget="",
            exchange_date="",
            creator_id=10,
            creator_display_name="Org",
            creator_wishlist="",
        )
        await self.db.add_participant(game.id, 20, "Guest", "")
        await self.db.remove_participant(game.id, 20)
        self.assertEqual(len(await self.db.get_participants(game.id)), 1)

        await self.db.delete_game(game.id)
        self.assertIsNone(await self.db.get_game_by_id(game.id))
        self.assertEqual(await self.db.get_participants(game.id), [])

    def test_neon_dsn_normalization_and_placeholders(self) -> None:
        dsn, ssl_arg = normalize_postgres_dsn(
            "postgres://u:p@ep-cool-123-pooler.us-east-2.aws.neon.tech/neondb"
            "?sslmode=require&channel_binding=require"
        )
        self.assertEqual(
            dsn,
            "postgresql://u:p@ep-cool-123-pooler.us-east-2.aws.neon.tech/neondb",
        )
        self.assertEqual(ssl_arg, "require")

        self.assertEqual(
            convert_placeholders("SELECT * FROM games WHERE id = ? AND status = ?"),
            "SELECT * FROM games WHERE id = $1 AND status = $2",
        )

    async def test_wishlist_photo_persistence_and_migration(self) -> None:
        from types import SimpleNamespace
        import aiosqlite
        from bot.handlers.common import (
            extract_wishlist_from_message,
            format_wishlist_display,
        )

        # Create game with photo wishlist, join with text+photo, update name only (photo preserved)
        game = await self.db.create_game(
            title="Photo Wish",
            budget="",
            exchange_date="",
            creator_id=100,
            creator_display_name="Aziz",
            creator_wishlist="AirPods case",
            creator_wishlist_photo_id="photo_file_1",
        )
        creator = await self.db.get_participant(game.id, 100)
        assert creator is not None
        self.assertEqual(creator.wishlist_photo_id, "photo_file_1")

        # Updating only display_name must keep wishlist_photo_id intact
        updated = await self.db.update_participant_profile(
            game.id, 100, display_name="Azizbek"
        )
        assert updated is not None
        self.assertEqual(updated.display_name, "Azizbek")
        self.assertEqual(updated.wishlist_photo_id, "photo_file_1")

        # Updating wishlist to text-only clears photo_id
        updated2 = await self.db.update_participant_profile(
            game.id, 100, wishlist="Faqat kitob", wishlist_photo_id=""
        )
        assert updated2 is not None
        self.assertEqual(updated2.wishlist, "Faqat kitob")
        self.assertEqual(updated2.wishlist_photo_id, "")

        # Extract helper tests
        photo_msg = SimpleNamespace(
            photo=[SimpleNamespace(file_id="small"), SimpleNamespace(file_id="large_id")],
            caption="  Krasovka  ",
            text=None,
        )
        self.assertEqual(
            extract_wishlist_from_message(photo_msg),  # type: ignore[arg-type]
            ("Krasovka", "large_id", True),
        )
        self.assertIn("📷", format_wishlist_display("Krasovka", "large_id", "uz"))
        self.assertIn("📷", format_wishlist_display("", "large_id", "uz"))

        # Legacy SQLite DB without wishlist_photo_id column migrates cleanly
        legacy_path = Path(self._tmpdir.name) / "legacy.db"
        async with aiosqlite.connect(legacy_path) as conn:
            await conn.executescript(
                """
                CREATE TABLE participants (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    game_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    display_name TEXT NOT NULL,
                    wishlist TEXT NOT NULL DEFAULT '',
                    recipient_user_id INTEGER DEFAULT NULL,
                    gift_ready INTEGER NOT NULL DEFAULT 0,
                    joined_at TEXT NOT NULL
                );
                """
            )
            await conn.commit()

        legacy_db = Database(legacy_path)
        await legacy_db.init()
        async with aiosqlite.connect(legacy_path) as conn:
            cur = await conn.execute("PRAGMA table_info(participants)")
            cols = {str(r[1]) for r in await cur.fetchall()}
        self.assertIn("wishlist_photo_id", cols)


if __name__ == "__main__":
    unittest.main()
