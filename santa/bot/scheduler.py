from __future__ import annotations

import asyncio
import logging
from datetime import date

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError

from bot.database import Database
from bot.handlers.common import escape, today_in_tz
from bot.i18n import format_date_display, t
from bot.keyboards import assignment_actions_kb

logger = logging.getLogger(__name__)


async def check_and_send_reminders(bot: Bot, db: Database, tz_name: str) -> int:
    """
    Check active games with an exchange date and send 3-day and 1-day reminders.
    Returns total number of reminder messages sent.
    """
    today = today_in_tz(tz_name)
    games = await db.get_active_games_with_date()
    total_sent = 0

    for game in games:
        try:
            exchange_dt = date.fromisoformat(game.exchange_date)
        except ValueError:
            continue

        days_left = (exchange_dt - today).days
        target_milestone = None
        if days_left == 3 and not game.reminded_3d:
            target_milestone = 3
        elif days_left == 1 and not game.reminded_1d:
            target_milestone = 1

        if target_milestone is None:
            continue

        participants = await db.get_participants(game.id)
        by_user = {p.user_id: p for p in participants}

        for santa in participants:
            recipient = (
                by_user.get(santa.recipient_user_id)
                if santa.recipient_user_id is not None
                else None
            )
            if recipient is None:
                continue

            lang = await db.get_user_lang(santa.user_id)
            date_text = format_date_display(game.exchange_date, lang)
            key = (
                f"reminder_{target_milestone}d_ready"
                if santa.gift_ready
                else f"reminder_{target_milestone}d_pending"
            )
            msg_text = t(
                lang,
                key,
                title=escape(game.title),
                exchange_date=date_text,
                recipient_name=escape(recipient.display_name),
            )
            try:
                await bot.send_message(
                    santa.user_id,
                    msg_text,
                    reply_markup=assignment_actions_kb(
                        game.id,
                        santa.gift_ready,
                        lang,
                        has_wish_photo=bool(recipient.wishlist_photo_id),
                    ),
                )
                total_sent += 1
            except TelegramAPIError as exc:
                logger.warning(
                    "Failed to send %dd reminder to user %s for game %s: %s",
                    target_milestone,
                    santa.user_id,
                    game.id,
                    exc,
                )

        await db.mark_reminded(game.id, target_milestone)
        logger.info("Sent %dd reminders for game %s (%s)", target_milestone, game.id, game.title)

    return total_sent


async def reminder_loop(
    bot: Bot,
    db: Database,
    tz_name: str,
    interval_seconds: int,
) -> None:
    logger.info("Reminder loop started (interval=%ss, tz=%s)", interval_seconds, tz_name)
    while True:
        try:
            await check_and_send_reminders(bot, db, tz_name)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Error while checking reminders")
        await asyncio.sleep(interval_seconds)
