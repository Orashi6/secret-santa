from __future__ import annotations

from aiogram import Bot, F, Router
from aiogram.enums import ChatType
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from bot.config import Config
from bot.database import Database
from bot.handlers.common import (
    ALL_MENU_BUTTONS,
    all_lang_button_texts,
    escape,
    extract_wishlist_from_message,
    get_invite_link,
    parse_exchange_date,
)
from bot.i18n import format_date_display, t
from bot.keyboards import cancel_kb, name_or_cancel_kb, skip_or_cancel_kb
from bot.states import CreateGameStates

router = Router(name="game_create")
router.message.filter(F.chat.type == ChatType.PRIVATE)
router.callback_query.filter(F.message.chat.type == ChatType.PRIVATE)


@router.message(Command("newgame"))
@router.message(F.text.in_(all_lang_button_texts("btn_new_game")))
async def start_create_game(message: Message, state: FSMContext, db: Database) -> None:
    assert message.from_user is not None
    await state.clear()
    lang = await db.get_user_lang(message.from_user.id)
    await state.set_state(CreateGameStates.waiting_title)
    await message.answer(t(lang, "create_ask_title"), reply_markup=cancel_kb(lang))


_NOT_NAV = ~F.text.startswith("/") & ~F.text.in_(ALL_MENU_BUTTONS)


@router.message(CreateGameStates.waiting_title, _NOT_NAV)
async def process_title(message: Message, state: FSMContext, db: Database) -> None:
    assert message.from_user is not None
    lang = await db.get_user_lang(message.from_user.id)
    title = (message.text or "").strip()
    if len(title) < 2 or len(title) > 80:
        await message.answer(t(lang, "create_title_invalid"), reply_markup=cancel_kb(lang))
        return

    await state.update_data(title=title)
    await state.set_state(CreateGameStates.waiting_budget)
    await message.answer(t(lang, "create_ask_budget"), reply_markup=skip_or_cancel_kb(lang))


@router.message(CreateGameStates.waiting_budget, _NOT_NAV)
async def process_budget(message: Message, state: FSMContext, db: Database) -> None:
    assert message.from_user is not None
    lang = await db.get_user_lang(message.from_user.id)
    budget = (message.text or "").strip()[:100]
    await state.update_data(budget=budget)
    await state.set_state(CreateGameStates.waiting_date)
    await message.answer(t(lang, "create_ask_date"), reply_markup=skip_or_cancel_kb(lang))


@router.callback_query(CreateGameStates.waiting_budget, F.data == "fsm:skip")
async def skip_budget(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    lang = await db.get_user_lang(callback.from_user.id)
    await state.update_data(budget="")
    await state.set_state(CreateGameStates.waiting_date)
    if callback.message:
        await callback.message.edit_text(
            t(lang, "create_ask_date"),
            reply_markup=skip_or_cancel_kb(lang),
        )
    await callback.answer()


@router.message(CreateGameStates.waiting_date, _NOT_NAV)
async def process_date(
    message: Message,
    state: FSMContext,
    db: Database,
    config: Config,
) -> None:
    assert message.from_user is not None
    lang = await db.get_user_lang(message.from_user.id)
    iso_date = parse_exchange_date(message.text or "", config.timezone)
    if iso_date is None:
        await message.answer(
            t(lang, "create_date_invalid"),
            reply_markup=skip_or_cancel_kb(lang),
        )
        return

    await state.update_data(exchange_date=iso_date)
    await state.set_state(CreateGameStates.waiting_name)
    await message.answer(t(lang, "create_ask_name"), reply_markup=name_or_cancel_kb(lang))


@router.callback_query(CreateGameStates.waiting_date, F.data == "fsm:skip")
async def skip_date(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    lang = await db.get_user_lang(callback.from_user.id)
    await state.update_data(exchange_date="")
    await state.set_state(CreateGameStates.waiting_name)
    if callback.message:
        await callback.message.edit_text(
            t(lang, "create_ask_name"),
            reply_markup=name_or_cancel_kb(lang),
        )
    await callback.answer()


@router.message(CreateGameStates.waiting_name, _NOT_NAV)
async def process_creator_name(message: Message, state: FSMContext, db: Database) -> None:
    assert message.from_user is not None
    lang = await db.get_user_lang(message.from_user.id)
    name = (message.text or "").strip()
    if len(name) < 2 or len(name) > 60:
        await message.answer(t(lang, "name_invalid"), reply_markup=name_or_cancel_kb(lang))
        return

    await state.update_data(display_name=name)
    await state.set_state(CreateGameStates.waiting_wishlist)
    await message.answer(t(lang, "create_ask_wishlist"), reply_markup=skip_or_cancel_kb(lang))


@router.callback_query(CreateGameStates.waiting_name, F.data == "fsm:use_tg_name")
async def use_tg_name_creator(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    lang = await db.get_user_lang(callback.from_user.id)
    tg_name = callback.from_user.full_name.strip()[:60] or f"User {callback.from_user.id}"
    await state.update_data(display_name=tg_name)
    await state.set_state(CreateGameStates.waiting_wishlist)
    if callback.message:
        await callback.message.edit_text(
            t(lang, "create_ask_wishlist"),
            reply_markup=skip_or_cancel_kb(lang),
        )
    await callback.answer()


async def _finalize_game_creation(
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

    game = await db.create_game(
        title=str(data["title"]),
        budget=str(data.get("budget", "")),
        exchange_date=str(data.get("exchange_date", "")),
        creator_id=user_id,
        creator_display_name=str(data["display_name"]),
        creator_wishlist=wishlist,
        creator_wishlist_photo_id=wishlist_photo_id,
    )

    invite_link = await get_invite_link(bot, game.code)
    budget_text = escape(game.budget) if game.budget else t(lang, "not_specified")
    date_text = format_date_display(game.exchange_date, lang)

    open_room_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_my_games"),
                    callback_data=f"game:open:{game.id}",
                )
            ]
        ]
    )

    await target_message.answer(
        t(
            lang,
            "game_created",
            title=escape(game.title),
            budget=budget_text,
            exchange_date=date_text,
            code=game.code,
            invite_link=invite_link,
        ),
        reply_markup=open_room_kb,
        disable_web_page_preview=True,
    )


@router.message(CreateGameStates.waiting_wishlist, _NOT_NAV)
async def process_creator_wishlist(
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
    await _finalize_game_creation(
        message, message.from_user.id, wishlist, photo_id, state, db, bot, lang
    )


@router.callback_query(CreateGameStates.waiting_wishlist, F.data == "fsm:skip")
async def skip_creator_wishlist(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    bot: Bot,
) -> None:
    lang = await db.get_user_lang(callback.from_user.id)
    await callback.answer()
    if callback.message:
        await callback.message.edit_reply_markup(reply_markup=None)
        await _finalize_game_creation(
            callback.message,
            callback.from_user.id,
            "",
            "",
            state,
            db,
            bot,
            lang,
        )
