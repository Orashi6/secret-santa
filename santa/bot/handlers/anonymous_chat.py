from __future__ import annotations

import logging

from aiogram import Bot, F, Router
from aiogram.enums import ChatType
from aiogram.exceptions import TelegramAPIError
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.database import Database
from bot.handlers.common import ALL_MENU_BUTTONS, escape
from bot.i18n import t
from bot.keyboards import cancel_kb, reply_to_recipient_kb, reply_to_santa_kb
from bot.states import AnonChatStates

logger = logging.getLogger(__name__)

router = Router(name="anonymous_chat")
router.message.filter(F.chat.type == ChatType.PRIVATE)
router.callback_query.filter(F.message.chat.type == ChatType.PRIVATE)


@router.callback_query(F.data.startswith("anon:to_recipient:"))
async def cb_start_msg_to_recipient(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
) -> None:
    game_id = int(callback.data.split(":")[2])
    user_id = callback.from_user.id
    lang = await db.get_user_lang(user_id)

    game = await db.get_game_by_id(game_id)
    recipient = await db.get_recipient_for_santa(game_id, user_id)
    if game is None or game.status != "started" or recipient is None:
        await callback.answer(t(lang, "game_not_started"), show_alert=True)
        return

    await state.set_state(AnonChatStates.waiting_message)
    await state.update_data(game_id=game_id, direction="santa_to_recipient")
    if callback.message:
        await callback.message.answer(
            t(
                lang,
                "anon_prompt_to_recipient",
                title=escape(game.title),
                recipient_name=escape(recipient.display_name),
            ),
            reply_markup=cancel_kb(lang),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("anon:to_santa:"))
async def cb_start_msg_to_santa(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
) -> None:
    game_id = int(callback.data.split(":")[2])
    user_id = callback.from_user.id
    lang = await db.get_user_lang(user_id)

    game = await db.get_game_by_id(game_id)
    santa = await db.get_santa_for_recipient(game_id, user_id)
    if game is None or game.status != "started" or santa is None:
        await callback.answer(t(lang, "game_not_started"), show_alert=True)
        return

    await state.set_state(AnonChatStates.waiting_message)
    await state.update_data(game_id=game_id, direction="recipient_to_santa")
    if callback.message:
        await callback.message.answer(
            t(lang, "anon_prompt_to_santa", title=escape(game.title)),
            reply_markup=cancel_kb(lang),
        )
    await callback.answer()


_NOT_NAV = ~F.text.startswith("/") & ~F.text.in_(ALL_MENU_BUTTONS)


@router.message(AnonChatStates.waiting_message, _NOT_NAV)
async def process_anon_message(
    message: Message,
    state: FSMContext,
    db: Database,
    bot: Bot,
) -> None:
    assert message.from_user is not None
    sender_id = message.from_user.id
    lang = await db.get_user_lang(sender_id)

    text = (message.text or "").strip()
    if not text:
        await message.answer(t(lang, "anon_text_only"), reply_markup=cancel_kb(lang))
        return

    data = await state.get_data()
    await state.clear()

    game_id = int(data["game_id"])
    direction = str(data["direction"])

    game = await db.get_game_by_id(game_id)
    sender_participant = await db.get_participant(game_id, sender_id)
    if game is None or game.status != "started" or sender_participant is None:
        await message.answer(t(lang, "game_not_started"))
        return

    if direction == "santa_to_recipient":
        target = await db.get_recipient_for_santa(game_id, sender_id)
        if target is None:
            await message.answer(t(lang, "game_not_started"))
            return
        target_lang = await db.get_user_lang(target.user_id)
        outgoing_text = t(
            target_lang,
            "anon_from_santa",
            title=escape(game.title),
            text=escape(text),
        )
        reply_kb = reply_to_santa_kb(game_id, target_lang)
    else:
        target = await db.get_santa_for_recipient(game_id, sender_id)
        if target is None:
            await message.answer(t(lang, "game_not_started"))
            return
        target_lang = await db.get_user_lang(target.user_id)
        outgoing_text = t(
            target_lang,
            "anon_from_recipient",
            sender_name=escape(sender_participant.display_name),
            title=escape(game.title),
            text=escape(text),
        )
        reply_kb = reply_to_recipient_kb(game_id, target_lang)

    try:
        await bot.send_message(target.user_id, outgoing_text, reply_markup=reply_kb)
        await db.log_anon_message(
            game_id=game_id,
            sender_user_id=sender_id,
            receiver_user_id=target.user_id,
            direction=direction,
            text=text,
        )
        await message.answer(t(lang, "anon_sent"))
    except TelegramAPIError as exc:
        logger.warning("Failed to deliver anonymous message to %s: %s", target.user_id, exc)
        await message.answer(t(lang, "anon_delivery_failed"))
