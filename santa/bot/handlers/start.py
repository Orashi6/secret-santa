from __future__ import annotations

from aiogram import F, Router
from aiogram.enums import ChatType
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.database import Database
from bot.handlers.common import all_lang_button_texts
from bot.handlers.game_join import begin_join_by_code
from bot.i18n import SUPPORTED_LANGS, t
from bot.keyboards import lang_kb, main_menu_kb

router = Router(name="start")


@router.message(
    F.chat.type != ChatType.PRIVATE,
    Command(commands=["start", "newgame", "join", "games", "lang"]),
)
async def group_chat_guard(message: Message, db: Database) -> None:
    lang = "uz"
    if message.from_user:
        lang = await db.get_user_lang(message.from_user.id)
    await message.reply(t(lang, "private_only"))


@router.message(F.chat.type == ChatType.PRIVATE, CommandStart())
async def cmd_start(
    message: Message,
    command: CommandObject,
    state: FSMContext,
    db: Database,
) -> None:
    assert message.from_user is not None
    await state.clear()

    user = message.from_user
    default_lang = (user.language_code or "uz")[:2]
    if default_lang not in SUPPORTED_LANGS:
        default_lang = "uz"

    lang = await db.upsert_user(
        telegram_id=user.id,
        username=user.username,
        full_name=user.full_name,
        default_lang=default_lang,
    )

    # Handle deep link: /start join_<CODE>
    args = (command.args or "").strip()
    if args.lower().startswith("join_") and len(args) > 5:
        code = args[5:].strip().upper()
        await message.answer(
            t(lang, "welcome"),
            reply_markup=main_menu_kb(lang),
        )
        await begin_join_by_code(message, state, db, lang, code)
        return

    await message.answer(
        t(lang, "welcome"),
        reply_markup=main_menu_kb(lang),
    )


@router.message(F.chat.type == ChatType.PRIVATE, Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext, db: Database) -> None:
    assert message.from_user is not None
    await state.clear()
    lang = await db.get_user_lang(message.from_user.id)
    await message.answer(t(lang, "cancelled"), reply_markup=main_menu_kb(lang))


@router.callback_query(F.data == "fsm:cancel")
async def cb_fsm_cancel(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    await state.clear()
    lang = await db.get_user_lang(callback.from_user.id)
    if callback.message:
        await callback.message.edit_text(t(lang, "cancelled"))
    await callback.answer()


@router.message(F.chat.type == ChatType.PRIVATE, Command("lang"))
@router.message(
    F.chat.type == ChatType.PRIVATE,
    F.text.in_(all_lang_button_texts("btn_lang")),
)
async def cmd_lang(message: Message, state: FSMContext, db: Database) -> None:
    assert message.from_user is not None
    await state.clear()
    lang = await db.get_user_lang(message.from_user.id)
    await message.answer(t(lang, "choose_lang"), reply_markup=lang_kb())


@router.callback_query(F.data.startswith("lang:"))
async def cb_set_lang(callback: CallbackQuery, db: Database) -> None:
    chosen = callback.data.split(":", 1)[1] if callback.data else "uz"
    if chosen not in SUPPORTED_LANGS:
        chosen = "uz"
    await db.set_user_lang(callback.from_user.id, chosen)
    if callback.message:
        await callback.message.edit_text(t(chosen, "lang_saved"))
        await callback.message.answer(
            t(chosen, "welcome"),
            reply_markup=main_menu_kb(chosen),
        )
    await callback.answer()
