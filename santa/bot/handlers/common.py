from __future__ import annotations

import html
from datetime import date, datetime, timedelta, timezone
from typing import Optional, Set
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from aiogram import Bot

from bot.database import Database, Game, Participant
from bot.i18n import SUPPORTED_LANGS, format_date_display, t

_BOT_USERNAME_CACHE: Optional[str] = None


def get_tz(tz_name: str):
    try:
        return ZoneInfo(tz_name)
    except ZoneInfoNotFoundError:
        return timezone(timedelta(hours=5))


def today_in_tz(tz_name: str) -> date:
    return datetime.now(get_tz(tz_name)).date()


def parse_exchange_date(raw: str, tz_name: str) -> Optional[str]:
    """
    Parse DD.MM.YYYY (or YYYY-MM-DD) into ISO YYYY-MM-DD.
    Returns None if invalid or in the past.
    """
    cleaned = raw.strip()
    parsed: Optional[date] = None
    for fmt in ("%d.%m.%Y", "%Y-%m-%d", "%d/%m/%Y"):
        try:
            parsed = datetime.strptime(cleaned, fmt).date()
            break
        except ValueError:
            continue
    if parsed is None:
        return None
    if parsed < today_in_tz(tz_name):
        return None
    return parsed.isoformat()


def all_lang_button_texts(key: str) -> Set[str]:
    return {t(lang, key) for lang in SUPPORTED_LANGS}


ALL_MENU_BUTTONS: Set[str] = (
    all_lang_button_texts("btn_new_game")
    | all_lang_button_texts("btn_join_game")
    | all_lang_button_texts("btn_my_games")
    | all_lang_button_texts("btn_lang")
)


async def get_invite_link(bot: Bot, code: str) -> str:
    global _BOT_USERNAME_CACHE
    if not _BOT_USERNAME_CACHE:
        me = await bot.get_me()
        _BOT_USERNAME_CACHE = me.username or ""
    if _BOT_USERNAME_CACHE:
        return f"https://t.me/{_BOT_USERNAME_CACHE}?start=join_{code}"
    return code


def escape(text: str) -> str:
    return html.escape(text, quote=False)


async def render_game_room(
    bot: Bot,
    db: Database,
    game: Game,
    participant: Participant,
    lang: str,
) -> tuple[str, int]:
    participants = await db.get_participants(game.id)
    status_text = t(lang, f"status_{game.status}")
    budget_text = escape(game.budget) if game.budget else t(lang, "not_specified")
    date_text = format_date_display(game.exchange_date, lang)

    if game.status == "open":
        invite_link = await get_invite_link(bot, game.code)
        invite_block = t(lang, "invite_block", code=game.code, invite_link=invite_link)
    else:
        invite_block = ""

    gift_status_line = ""
    if game.status == "started":
        gift_status_line = (
            t(lang, "gift_status_ready")
            if participant.gift_ready
            else t(lang, "gift_status_pending")
        )

    my_wishlist = (
        escape(participant.wishlist)
        if participant.wishlist
        else t(lang, "no_wishlist")
    )

    text = t(
        lang,
        "game_details",
        title=escape(game.title),
        status=status_text,
        budget=budget_text,
        exchange_date=date_text,
        count=len(participants),
        invite_block=invite_block,
        my_name=escape(participant.display_name),
        my_wishlist=my_wishlist,
        gift_status_line=gift_status_line,
    ).strip()

    return text, len(participants)
