from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import dataclass
from typing import List, Sequence, Set

from aiogram import Bot, F, Router
from aiogram.enums import ChatType
from aiogram.exceptions import (
    TelegramAPIError,
    TelegramBadRequest,
    TelegramForbiddenError,
    TelegramRetryAfter,
)
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.config import Config
from bot.database import Database
from bot.handlers.common import ALL_MENU_BUTTONS, escape
from bot.i18n import t
from bot.keyboards import (
    admin_back_kb,
    admin_broadcast_audience_kb,
    admin_broadcast_confirm_kb,
    admin_confirm_delete_game_kb,
    admin_games_kb,
    admin_menu_kb,
    cancel_kb,
)
from bot.states import AdminBroadcastStates

logger = logging.getLogger(__name__)

router = Router(name="admin")
router.message.filter(F.chat.type == ChatType.PRIVATE)
router.callback_query.filter(F.message.chat.type == ChatType.PRIVATE)

_NOT_NAV = ~F.text.startswith("/") & ~F.text.in_(ALL_MENU_BUTTONS)
_BROADCAST_LOCK = asyncio.Lock()
_BACKGROUND_TASKS: Set[asyncio.Task[None]] = set()

AUDIENCE_KEY_MAP = {
    "all": "admin_aud_all",
    "active": "admin_aud_active",
    "uz": "admin_aud_uz",
    "ru": "admin_aud_ru",
    "en": "admin_aud_en",
}


@dataclass(frozen=True)
class BroadcastResult:
    total: int
    sent: int
    blocked: int
    failed: int
    elapsed: float


def is_admin(user_id: int, config: Config) -> bool:
    return user_id in config.admin_ids


async def _safe_edit(callback: CallbackQuery, text: str, reply_markup=None) -> None:
    if not callback.message:
        return
    try:
        await callback.message.edit_text(
            text,
            reply_markup=reply_markup,
            disable_web_page_preview=True,
        )
    except TelegramBadRequest as exc:
        if "message is not modified" not in str(exc).lower():
            raise


async def _resolve_audience_ids(db: Database, audience: str) -> List[int]:
    if audience == "all":
        return await db.get_all_user_ids()
    if audience == "active":
        return await db.get_active_game_user_ids()
    if audience in ("uz", "ru", "en"):
        return await db.get_all_user_ids(lang=audience)
    return []


async def run_broadcast(
    bot: Bot,
    from_chat_id: int,
    message_id: int,
    target_user_ids: Sequence[int],
    delay_seconds: float = 0.05,
) -> BroadcastResult:
    """Copy a message to all target_user_ids with rate limiting and retry handling."""
    start_ts = time.monotonic()
    sent = 0
    blocked = 0
    failed = 0

    for uid in target_user_ids:
        try:
            await bot.copy_message(
                chat_id=uid,
                from_chat_id=from_chat_id,
                message_id=message_id,
            )
            sent += 1
        except TelegramRetryAfter as exc:
            wait_s = max(float(exc.retry_after), 0.1) + 0.5
            logger.warning("Broadcast rate-limited; sleeping %.1fs", wait_s)
            await asyncio.sleep(wait_s)
            try:
                await bot.copy_message(
                    chat_id=uid,
                    from_chat_id=from_chat_id,
                    message_id=message_id,
                )
                sent += 1
            except TelegramForbiddenError:
                blocked += 1
            except TelegramAPIError as retry_exc:
                logger.warning("Broadcast retry failed for %s: %s", uid, retry_exc)
                failed += 1
        except TelegramForbiddenError:
            blocked += 1
        except TelegramBadRequest as exc:
            msg_lower = str(exc).lower()
            if "chat not found" in msg_lower or "user is deactivated" in msg_lower:
                blocked += 1
            else:
                logger.warning("Broadcast BadRequest for %s: %s", uid, exc)
                failed += 1
        except TelegramAPIError as exc:
            logger.warning("Broadcast failed for %s: %s", uid, exc)
            failed += 1

        if delay_seconds > 0:
            await asyncio.sleep(delay_seconds)

    elapsed = time.monotonic() - start_ts
    return BroadcastResult(
        total=len(target_user_ids),
        sent=sent,
        blocked=blocked,
        failed=failed,
        elapsed=elapsed,
    )


# ---------- Admin Entry & Main Menu ----------


@router.message(Command("admin"))
async def cmd_admin(
    message: Message,
    state: FSMContext,
    db: Database,
    config: Config,
) -> None:
    assert message.from_user is not None
    lang = await db.get_user_lang(message.from_user.id)
    if not is_admin(message.from_user.id, config):
        await message.answer(t(lang, "admin_denied"))
        return

    await state.clear()
    await message.answer(t(lang, "admin_title"), reply_markup=admin_menu_kb(lang))


@router.callback_query(F.data == "admin:menu")
async def cb_admin_menu(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    config: Config,
) -> None:
    lang = await db.get_user_lang(callback.from_user.id)
    if not is_admin(callback.from_user.id, config):
        await callback.answer(t(lang, "admin_denied"), show_alert=True)
        return

    await state.clear()
    await _safe_edit(callback, t(lang, "admin_title"), reply_markup=admin_menu_kb(lang))
    await callback.answer()


# ---------- Statistics ----------


@router.callback_query(F.data == "admin:stats")
async def cb_admin_stats(
    callback: CallbackQuery,
    db: Database,
    config: Config,
) -> None:
    lang = await db.get_user_lang(callback.from_user.id)
    if not is_admin(callback.from_user.id, config):
        await callback.answer(t(lang, "admin_denied"), show_alert=True)
        return

    stats = await db.get_stats()
    db_backend = "PostgreSQL (Neon)" if db.is_postgres else "SQLite"
    text = t(
        lang,
        "admin_stats_text",
        total_users=stats.total_users,
        uz=stats.users_by_lang.get("uz", 0),
        ru=stats.users_by_lang.get("ru", 0),
        en=stats.users_by_lang.get("en", 0),
        total_games=stats.total_games,
        open_games=stats.open_games,
        started_games=stats.started_games,
        finished_games=stats.finished_games,
        total_participants=stats.total_participants,
        total_anon_messages=stats.total_anon_messages,
        db_backend=db_backend,
    )
    await _safe_edit(callback, text, reply_markup=admin_back_kb(lang, refresh_cb="admin:stats"))
    await callback.answer()


# ---------- Recent Games & Moderation ----------


@router.callback_query(F.data == "admin:games")
async def cb_admin_games(
    callback: CallbackQuery,
    db: Database,
    config: Config,
) -> None:
    lang = await db.get_user_lang(callback.from_user.id)
    if not is_admin(callback.from_user.id, config):
        await callback.answer(t(lang, "admin_denied"), show_alert=True)
        return

    games = await db.get_recent_games(limit=10)
    if not games:
        await _safe_edit(
            callback,
            t(lang, "admin_games_empty"),
            reply_markup=admin_back_kb(lang, refresh_cb="admin:games"),
        )
    else:
        await _safe_edit(
            callback,
            t(lang, "admin_games_header", count=len(games)),
            reply_markup=admin_games_kb(games, lang),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("admin:game_del_ask:"))
async def cb_admin_game_del_ask(
    callback: CallbackQuery,
    db: Database,
    config: Config,
) -> None:
    lang = await db.get_user_lang(callback.from_user.id)
    if not is_admin(callback.from_user.id, config):
        await callback.answer(t(lang, "admin_denied"), show_alert=True)
        return

    game_id = int(callback.data.split(":")[2])
    game = await db.get_game_by_id(game_id)
    if game is None:
        await callback.answer(t(lang, "game_not_found"), show_alert=True)
        return

    participants = await db.get_participants(game_id)
    await _safe_edit(
        callback,
        t(
            lang,
            "admin_game_del_confirm",
            title=escape(game.title),
            code=game.code,
            count=len(participants),
        ),
        reply_markup=admin_confirm_delete_game_kb(game_id, lang),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin:game_del_run:"))
async def cb_admin_game_del_run(
    callback: CallbackQuery,
    db: Database,
    config: Config,
) -> None:
    lang = await db.get_user_lang(callback.from_user.id)
    if not is_admin(callback.from_user.id, config):
        await callback.answer(t(lang, "admin_denied"), show_alert=True)
        return

    game_id = int(callback.data.split(":")[2])
    game = await db.get_game_by_id(game_id)
    if game is None:
        await callback.answer(t(lang, "game_not_found"), show_alert=True)
        return

    title = game.title
    await db.delete_game(game_id)
    await _safe_edit(
        callback,
        t(lang, "game_deleted", title=escape(title)),
        reply_markup=admin_back_kb(lang),
    )
    await callback.answer()


# ---------- Recent Users ----------


@router.callback_query(F.data == "admin:users")
async def cb_admin_users(
    callback: CallbackQuery,
    db: Database,
    config: Config,
) -> None:
    lang = await db.get_user_lang(callback.from_user.id)
    if not is_admin(callback.from_user.id, config):
        await callback.answer(t(lang, "admin_denied"), show_alert=True)
        return

    users = await db.get_recent_users(limit=15)
    if not users:
        await _safe_edit(
            callback,
            t(lang, "admin_users_empty"),
            reply_markup=admin_back_kb(lang, refresh_cb="admin:users"),
        )
        await callback.answer()
        return

    lines: List[str] = []
    for idx, u in enumerate(users, start=1):
        name = escape(str(u.get("full_name") or "—"))
        uname = str(u.get("username") or "").strip()
        uname_part = f" (@{escape(uname)})" if uname else ""
        u_lang = str(u.get("lang") or "uz").upper()
        lines.append(f"{idx}. {name}{uname_part} — <code>{u['telegram_id']}</code> [{u_lang}]")

    await _safe_edit(
        callback,
        t(lang, "admin_users_header", count=len(users), lines="\n".join(lines)),
        reply_markup=admin_back_kb(lang, refresh_cb="admin:users"),
    )
    await callback.answer()


# ---------- Broadcast Flow ----------


@router.callback_query(F.data == "admin:broadcast")
async def cb_admin_broadcast(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    config: Config,
) -> None:
    lang = await db.get_user_lang(callback.from_user.id)
    if not is_admin(callback.from_user.id, config):
        await callback.answer(t(lang, "admin_denied"), show_alert=True)
        return

    if _BROADCAST_LOCK.locked():
        await callback.answer(t(lang, "admin_bc_already_running"), show_alert=True)
        return

    await state.clear()
    await _safe_edit(
        callback,
        t(lang, "admin_bc_choose_aud"),
        reply_markup=admin_broadcast_audience_kb(lang),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin:bc_aud:"))
async def cb_admin_bc_audience(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    config: Config,
) -> None:
    lang = await db.get_user_lang(callback.from_user.id)
    if not is_admin(callback.from_user.id, config):
        await callback.answer(t(lang, "admin_denied"), show_alert=True)
        return

    audience = callback.data.split(":")[2]
    if audience not in AUDIENCE_KEY_MAP:
        await callback.answer()
        return

    target_ids = await _resolve_audience_ids(db, audience)
    if not target_ids:
        await callback.answer(t(lang, "admin_bc_no_targets"), show_alert=True)
        return

    await state.set_state(AdminBroadcastStates.waiting_content)
    await state.update_data(audience=audience)

    audience_label = t(lang, AUDIENCE_KEY_MAP[audience])
    await _safe_edit(
        callback,
        t(lang, "admin_bc_ask_content", audience=audience_label, count=len(target_ids)),
        reply_markup=cancel_kb(lang),
    )
    await callback.answer()


@router.message(AdminBroadcastStates.waiting_content, _NOT_NAV)
async def process_broadcast_content(
    message: Message,
    state: FSMContext,
    db: Database,
    bot: Bot,
    config: Config,
) -> None:
    assert message.from_user is not None
    lang = await db.get_user_lang(message.from_user.id)
    if not is_admin(message.from_user.id, config):
        await state.clear()
        await message.answer(t(lang, "admin_denied"))
        return

    data = await state.get_data()
    audience = str(data.get("audience", "all"))
    target_ids = await _resolve_audience_ids(db, audience)
    if not target_ids:
        await state.clear()
        await message.answer(t(lang, "admin_bc_no_targets"), reply_markup=admin_menu_kb(lang))
        return

    await state.update_data(
        from_chat_id=message.chat.id,
        source_message_id=message.message_id,
    )
    await state.set_state(AdminBroadcastStates.confirming)

    # Show exact preview via copy_message
    await bot.copy_message(
        chat_id=message.chat.id,
        from_chat_id=message.chat.id,
        message_id=message.message_id,
    )
    audience_label = t(lang, AUDIENCE_KEY_MAP.get(audience, "admin_aud_all"))
    await message.answer(
        t(lang, "admin_bc_confirm", audience=audience_label, count=len(target_ids)),
        reply_markup=admin_broadcast_confirm_kb(lang),
    )


@router.callback_query(F.data == "admin:bc_cancel")
async def cb_admin_bc_cancel(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    config: Config,
) -> None:
    lang = await db.get_user_lang(callback.from_user.id)
    if not is_admin(callback.from_user.id, config):
        await callback.answer(t(lang, "admin_denied"), show_alert=True)
        return

    await state.clear()
    await _safe_edit(callback, t(lang, "cancelled"), reply_markup=admin_menu_kb(lang))
    await callback.answer()


@router.callback_query(AdminBroadcastStates.confirming, F.data == "admin:bc_send")
async def cb_admin_bc_send(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    bot: Bot,
    config: Config,
) -> None:
    admin_id = callback.from_user.id
    lang = await db.get_user_lang(admin_id)
    if not is_admin(admin_id, config):
        await state.clear()
        await callback.answer(t(lang, "admin_denied"), show_alert=True)
        return

    if _BROADCAST_LOCK.locked():
        await callback.answer(t(lang, "admin_bc_already_running"), show_alert=True)
        return

    data = await state.get_data()
    await state.clear()

    audience = str(data.get("audience", "all"))
    from_chat_id = int(data["from_chat_id"])
    source_message_id = int(data["source_message_id"])
    target_ids = await _resolve_audience_ids(db, audience)

    if not target_ids:
        await _safe_edit(callback, t(lang, "admin_bc_no_targets"), reply_markup=admin_menu_kb(lang))
        await callback.answer()
        return

    await _safe_edit(callback, t(lang, "admin_bc_started", count=len(target_ids)))
    await callback.answer()

    async def _execute_and_report() -> None:
        async with _BROADCAST_LOCK:
            result = await run_broadcast(
                bot=bot,
                from_chat_id=from_chat_id,
                message_id=source_message_id,
                target_user_ids=target_ids,
            )
            try:
                await bot.send_message(
                    admin_id,
                    t(
                        lang,
                        "admin_bc_done",
                        total=result.total,
                        sent=result.sent,
                        blocked=result.blocked,
                        failed=result.failed,
                        elapsed=result.elapsed,
                    ),
                    reply_markup=admin_menu_kb(lang),
                )
            except TelegramAPIError as exc:
                logger.warning("Failed to send broadcast report to admin %s: %s", admin_id, exc)

    task = asyncio.create_task(_execute_and_report())
    _BACKGROUND_TASKS.add(task)
    task.add_done_callback(_BACKGROUND_TASKS.discard)
