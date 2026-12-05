from __future__ import annotations

import logging

from aiogram import Bot, F, Router
from aiogram.enums import ChatType
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from bot.database import Database
from bot.handlers.common import (
    ALL_MENU_BUTTONS,
    all_lang_button_texts,
    escape,
    extract_wishlist_from_message,
)
from bot.i18n import format_date_display, t
from bot.keyboards import cancel_kb, name_or_cancel_kb, skip_or_cancel_kb
from bot.states import JoinGameStates

logger = logging.getLogger(__name__)

router = Router(name="game_join")
router.message.filter(F.chat.type == ChatType.PRIVATE)
router.callback_query.filter(F.message.chat.type == ChatType.PRIVATE)


async def begin_join_by_code(
    message: Message,
    state: FSMContext,
    db: Database,
    lang: str,
    code: str,
) -> None:
    assert message.from_user is not None
    game = await db.get_game_by_code(code)
    if game is None:
        await message.answer(t(lang, "game_not_found"))
        return

    existing = await db.get_participant(game.id, message.from_user.id)
    if existing is not None:
        open_kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text=f"🎄 {game.title}",
                        callback_data=f"game:open:{game.id}",
                    )
                ]
            ]
        )
        await message.answer(
            t(lang, "already_joined", title=escape(game.title)),
            reply_markup=open_kb,
        )
        return

    if game.status == "started":
        await message.answer(t(lang, "game_already_started"))
        return
    if game.status == "finished":
        await message.answer(t(lang, "game_already_finished"))
        return

    await state.set_state(JoinGameStates.waiting_name)
    await state.update_data(game_id=game.id)

    budget_text = escape(game.budget) if game.budget else t(lang, "not_specified")
    date_text = format_date_display(game.exchange_date, lang)
    await message.answer(
        t(
            lang,
            "join_intro",
            title=escape(game.title),
            budget=budget_text,
            exchange_date=date_text,
        ),
        reply_markup=name_or_cancel_kb(lang),
    )


@router.message(Command("join"))
@router.message(F.text.in_(all_lang_button_texts("btn_join_game")))
async def start_join_game(message: Message, state: FSMContext, db: Database) -> None:
    assert message.from_user is not None
    await state.clear()
    lang = await db.get_user_lang(message.from_user.id)
    await state.set_state(JoinGameStates.waiting_code)
    await message.answer(t(lang, "join_ask_code"), reply_markup=cancel_kb(lang))


_NOT_NAV = ~F.text.startswith("/") & ~F.text.in_(ALL_MENU_BUTTONS)


@router.message(JoinGameStates.waiting_code, _NOT_NAV)
async def process_join_code(message: Message, state: FSMContext, db: Database) -> None:
    assert message.from_user is not None
    lang = await db.get_user_lang(message.from_user.id)
    code = (message.text or "").strip().upper()
    if code.startswith("JOIN_"):
        code = code[5:]
    await state.clear()
    await begin_join_by_code(message, state, db, lang, code)


@router.message(JoinGameStates.waiting_name, _NOT_NAV)
async def process_join_name(message: Message, state: FSMContext, db: Database) -> None:
    assert message.from_user is not None
    lang = await db.get_user_lang(message.from_user.id)
    name = (message.text or "").strip()
    if len(name) < 2 or len(name) > 60:
        await message.answer(t(lang, "name_invalid"), reply_markup=name_or_cancel_kb(lang))
        return

    await state.update_data(display_name=name)
    await state.set_state(JoinGameStates.waiting_wishlist)
    await message.answer(t(lang, "join_ask_wishlist"), reply_markup=skip_or_cancel_kb(lang))


@router.callback_query(JoinGameStates.waiting_name, F.data == "fsm:use_tg_name")
async def use_tg_name_join(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    lang = await db.get_user_lang(callback.from_user.id)
    tg_name = callback.from_user.full_name.strip()[:60] or f"User {callback.from_user.id}"
    await state.update_data(display_name=tg_name)
    await state.set_state(JoinGameStates.waiting_wishlist)
    if callback.message:
        await callback.message.edit_text(
            t(lang, "join_ask_wishlist"),
            reply_markup=skip_or_cancel_kb(lang),
        )
    await callback.answer()


async def _finalize_join(
    target_message: Message,
    user_id: int,
    wishlist: str,
    wishlist_photo_id: str,
    state: FSMContext,
    db: Database,
    bot: Bot,
    lang: str,
) -> None:
    data = await state.get_data()
    await state.clear()

    game_id = int(data["game_id"])
    display_name = str(data["display_name"])

    game = await db.get_game_by_id(game_id)
    if game is None:
        await target_message.answer(t(lang, "game_not_found"))
        return
    if game.status != "open":
        await target_message.answer(t(lang, "game_already_started"))
        return

    existing = await db.get_participant(game.id, user_id)
    if existing is None:
        await db.add_participant(
            game.id, user_id, display_name, wishlist, wishlist_photo_id=wishlist_photo_id
        )

    open_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"🎄 {game.title}",
                    callback_data=f"game:open:{game.id}",
                )
            ]
        ]
    )
    await target_message.answer(
        t(lang, "joined_success", title=escape(game.title)),
        reply_markup=open_kb,
    )

    # Notify organizer about new participant
    if game.creator_id != user_id:
        try:
            participants = await db.get_participants(game.id)
            org_lang = await db.get_user_lang(game.creator_id)
            await bot.send_message(
                game.creator_id,
                t(
                    org_lang,
                    "notify_organizer_joined",
                    title=escape(game.title),
                    name=escape(display_name),
                    count=len(participants),
                ),
            )
        except TelegramAPIError as exc:
            logger.warning("Failed to notify organizer %s: %s", game.creator_id, exc)


@router.message(JoinGameStates.waiting_wishlist, _NOT_NAV)
async def process_join_wishlist(
    message: Message,
    state: FSMContext,
    db: Database,
    bot: Bot,
) -> None:
    assert message.from_user is not None
    lang = await db.get_user_lang(message.from_user.id)
    wishlist, photo_id, is_valid = extract_wishlist_from_message(message)
    if not is_valid:
        await message.answer(
            t(lang, "wish_invalid_input"),
            reply_markup=skip_or_cancel_kb(lang),
        )
        return
    await _finalize_join(
        message, message.from_user.id, wishlist, photo_id, state, db, bot, lang
    )


@router.callback_query(JoinGameStates.waiting_wishlist, F.data == "fsm:skip")
async def skip_join_wishlist(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    bot: Bot,
) -> None:
    lang = await db.get_user_lang(callback.from_user.id)
    await callback.answer()
    if callback.message:
        await callback.message.edit_reply_markup(reply_markup=None)
        await _finalize_join(
            callback.message,
            callback.from_user.id,
            "",
            "",
            state,
            db,
            bot,
            lang,
        )
