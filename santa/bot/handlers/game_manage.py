from __future__ import annotations

import logging
from typing import List

from aiogram import Bot, F, Router
from aiogram.enums import ChatType
from aiogram.exceptions import TelegramAPIError, TelegramBadRequest
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.database import Database
from bot.draw import generate_assignments
from bot.handlers.common import (
    ALL_MENU_BUTTONS,
    all_lang_button_texts,
    escape,
    extract_wishlist_from_message,
    format_wishlist_display,
    render_game_room,
)
from bot.i18n import format_date_display, t
from bot.keyboards import (
    assignment_actions_kb,
    back_to_game_kb,
    cancel_kb,
    confirm_delete_kb,
    confirm_draw_kb,
    finish_game_kb,
    game_room_kb,
    games_list_kb,
    skip_or_cancel_kb,
)
from bot.states import EditProfileStates

logger = logging.getLogger(__name__)

router = Router(name="game_manage")
router.message.filter(F.chat.type == ChatType.PRIVATE)
router.callback_query.filter(F.message.chat.type == ChatType.PRIVATE)


async def _safe_edit(
    callback: CallbackQuery,
    text: str,
    reply_markup=None,
    disable_web_page_preview: bool = True,
) -> None:
    if not callback.message:
        return
    if callback.message.photo:
        await callback.message.answer(
            text,
            reply_markup=reply_markup,
            disable_web_page_preview=disable_web_page_preview,
        )
        return
    try:
        await callback.message.edit_text(
            text,
            reply_markup=reply_markup,
            disable_web_page_preview=disable_web_page_preview,
        )
    except TelegramBadRequest as exc:
        if "message is not modified" not in str(exc).lower():
            raise


# ---------- Games List & Room ----------


@router.message(Command("games"))
@router.message(F.text.in_(all_lang_button_texts("btn_my_games")))
async def cmd_my_games(message: Message, state: FSMContext, db: Database) -> None:
    assert message.from_user is not None
    await state.clear()
    lang = await db.get_user_lang(message.from_user.id)
    games = await db.get_user_games(message.from_user.id)
    if not games:
        await message.answer(t(lang, "no_games"))
        return
    await message.answer(
        t(lang, "my_games_header"),
        reply_markup=games_list_kb(games, lang),
    )


@router.callback_query(F.data == "game:list")
async def cb_game_list(callback: CallbackQuery, db: Database) -> None:
    lang = await db.get_user_lang(callback.from_user.id)
    games = await db.get_user_games(callback.from_user.id)
    if not games:
        await _safe_edit(callback, t(lang, "no_games"))
    else:
        await _safe_edit(
            callback,
            t(lang, "my_games_header"),
            reply_markup=games_list_kb(games, lang),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("game:open:"))
async def cb_game_open(callback: CallbackQuery, db: Database, bot: Bot) -> None:
    game_id = int(callback.data.split(":")[2])
    user_id = callback.from_user.id
    lang = await db.get_user_lang(user_id)

    game = await db.get_game_by_id(game_id)
    participant = await db.get_participant(game_id, user_id)
    if game is None or participant is None:
        await callback.answer(t(lang, "game_not_found"), show_alert=True)
        return

    text, count = await render_game_room(bot, db, game, participant, lang)
    await _safe_edit(
        callback,
        text,
        reply_markup=game_room_kb(game, participant, count, lang),
    )
    await callback.answer()


# ---------- Participants List ----------


@router.callback_query(F.data.startswith("game:players:"))
async def cb_players_list(callback: CallbackQuery, db: Database) -> None:
    game_id = int(callback.data.split(":")[2])
    user_id = callback.from_user.id
    lang = await db.get_user_lang(user_id)

    game = await db.get_game_by_id(game_id)
    participant = await db.get_participant(game_id, user_id)
    if game is None or participant is None:
        await callback.answer(t(lang, "game_not_found"), show_alert=True)
        return

    participants = await db.get_participants(game_id)
    lines: List[str] = []
    for idx, p in enumerate(participants, start=1):
        badge = t(lang, "organizer_badge") if p.user_id == game.creator_id else ""
        lines.append(f"{idx}. {escape(p.display_name)}{badge}")

    await _safe_edit(
        callback,
        t(
            lang,
            "participants_list_header",
            title=escape(game.title),
            count=len(participants),
            lines="\n".join(lines),
        ),
        reply_markup=back_to_game_kb(game_id, lang),
    )
    await callback.answer()


# ---------- Edit Wishlist & Name ----------


@router.callback_query(F.data.startswith("game:edit_wish:"))
async def cb_edit_wishlist(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    game_id = int(callback.data.split(":")[2])
    user_id = callback.from_user.id
    lang = await db.get_user_lang(user_id)

    game = await db.get_game_by_id(game_id)
    participant = await db.get_participant(game_id, user_id)
    if game is None or participant is None or game.status == "finished":
        await callback.answer(t(lang, "game_not_found"), show_alert=True)
        return

    await state.set_state(EditProfileStates.waiting_wishlist)
    await state.update_data(game_id=game_id)
    if callback.message:
        await callback.message.answer(
            t(lang, "ask_new_wishlist"),
            reply_markup=skip_or_cancel_kb(lang),
        )
    await callback.answer()


async def _save_updated_wishlist(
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

    game = await db.get_game_by_id(game_id)
    updated = await db.update_participant_profile(
        game_id,
        user_id,
        wishlist=wishlist,
        wishlist_photo_id=wishlist_photo_id,
    )
    if game is None or updated is None:
        await target_message.answer(t(lang, "game_not_found"))
        return

    await target_message.answer(
        t(lang, "wishlist_updated"),
        reply_markup=back_to_game_kb(game_id, lang),
    )

    # If the draw already happened, notify this user's Secret Santa!
    if game.status == "started":
        santa = await db.get_santa_for_recipient(game_id, user_id)
        if santa is not None:
            try:
                santa_lang = await db.get_user_lang(santa.user_id)
                wish_text = format_wishlist_display(wishlist, wishlist_photo_id, santa_lang)
                notify_text = t(
                    santa_lang,
                    "wishlist_updated_notify_santa",
                    title=escape(game.title),
                    name=escape(updated.display_name),
                    wishlist=wish_text,
                )
                if wishlist_photo_id and len(notify_text) <= 1024:
                    await bot.send_photo(
                        santa.user_id,
                        photo=wishlist_photo_id,
                        caption=notify_text,
                    )
                elif wishlist_photo_id:
                    await bot.send_photo(santa.user_id, photo=wishlist_photo_id)
                    await bot.send_message(santa.user_id, notify_text)
                else:
                    await bot.send_message(santa.user_id, notify_text)
            except TelegramAPIError as exc:
                logger.warning("Could not notify Santa %s of wishlist update: %s", santa.user_id, exc)


_NOT_NAV = ~F.text.startswith("/") & ~F.text.in_(ALL_MENU_BUTTONS)


@router.message(EditProfileStates.waiting_wishlist, _NOT_NAV)
async def process_new_wishlist(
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
    await _save_updated_wishlist(
        message, message.from_user.id, wishlist, photo_id, state, db, bot, lang
    )


@router.callback_query(EditProfileStates.waiting_wishlist, F.data == "fsm:skip")
async def clear_wishlist(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    bot: Bot,
) -> None:
    lang = await db.get_user_lang(callback.from_user.id)
    await callback.answer()
    if callback.message:
        await callback.message.edit_reply_markup(reply_markup=None)
        await _save_updated_wishlist(
            callback.message,
            callback.from_user.id,
            "",
            "",
            state,
            db,
            bot,
            lang,
        )


@router.callback_query(F.data.startswith("game:edit_name:"))
async def cb_edit_name(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    game_id = int(callback.data.split(":")[2])
    user_id = callback.from_user.id
    lang = await db.get_user_lang(user_id)

    game = await db.get_game_by_id(game_id)
    participant = await db.get_participant(game_id, user_id)
    if game is None or participant is None or game.status == "finished":
        await callback.answer(t(lang, "game_not_found"), show_alert=True)
        return

    await state.set_state(EditProfileStates.waiting_name)
    await state.update_data(game_id=game_id)
    if callback.message:
        await callback.message.answer(t(lang, "ask_new_name"), reply_markup=cancel_kb(lang))
    await callback.answer()


@router.message(EditProfileStates.waiting_name, _NOT_NAV)
async def process_new_name(message: Message, state: FSMContext, db: Database) -> None:
    assert message.from_user is not None
    lang = await db.get_user_lang(message.from_user.id)
    new_name = (message.text or "").strip()
    if len(new_name) < 2 or len(new_name) > 60:
        await message.answer(t(lang, "name_invalid"), reply_markup=cancel_kb(lang))
        return

    data = await state.get_data()
    await state.clear()
    game_id = int(data["game_id"])
    await db.update_participant_profile(game_id, message.from_user.id, display_name=new_name)
    await message.answer(
        t(lang, "name_updated", name=escape(new_name)),
        reply_markup=back_to_game_kb(game_id, lang),
    )


# ---------- Leave & Delete ----------


@router.callback_query(F.data.startswith("game:leave:"))
async def cb_leave_game(callback: CallbackQuery, db: Database) -> None:
    game_id = int(callback.data.split(":")[2])
    user_id = callback.from_user.id
    lang = await db.get_user_lang(user_id)

    game = await db.get_game_by_id(game_id)
    if game is None:
        await callback.answer(t(lang, "game_not_found"), show_alert=True)
        return
    if game.status != "open":
        await callback.answer(t(lang, "game_not_open"), show_alert=True)
        return
    if game.creator_id == user_id:
        await callback.answer(t(lang, "creator_cannot_leave"), show_alert=True)
        return

    await db.remove_participant(game_id, user_id)
    await _safe_edit(callback, t(lang, "left_game", title=escape(game.title)))
    await callback.answer()


@router.callback_query(F.data.startswith("game:delete_ask:"))
async def cb_delete_ask(callback: CallbackQuery, db: Database) -> None:
    game_id = int(callback.data.split(":")[2])
    user_id = callback.from_user.id
    lang = await db.get_user_lang(user_id)

    game = await db.get_game_by_id(game_id)
    if game is None:
        await callback.answer(t(lang, "game_not_found"), show_alert=True)
        return
    if game.creator_id != user_id:
        await callback.answer(t(lang, "only_organizer"), show_alert=True)
        return
    if game.status != "open":
        await callback.answer(t(lang, "game_not_open"), show_alert=True)
        return

    await _safe_edit(
        callback,
        t(lang, "confirm_delete_text", title=escape(game.title)),
        reply_markup=confirm_delete_kb(game_id, lang),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("game:delete_run:"))
async def cb_delete_run(callback: CallbackQuery, db: Database) -> None:
    game_id = int(callback.data.split(":")[2])
    user_id = callback.from_user.id
    lang = await db.get_user_lang(user_id)

    game = await db.get_game_by_id(game_id)
    if game is None:
        await callback.answer(t(lang, "game_not_found"), show_alert=True)
        return
    if game.creator_id != user_id:
        await callback.answer(t(lang, "only_organizer"), show_alert=True)
        return

    title = game.title
    await db.delete_game(game_id)
    await _safe_edit(callback, t(lang, "game_deleted", title=escape(title)))
    await callback.answer()


# ---------- Run Draw ----------


@router.callback_query(F.data.startswith("game:draw_ask:"))
async def cb_draw_ask(callback: CallbackQuery, db: Database) -> None:
    game_id = int(callback.data.split(":")[2])
    user_id = callback.from_user.id
    lang = await db.get_user_lang(user_id)

    game = await db.get_game_by_id(game_id)
    if game is None:
        await callback.answer(t(lang, "game_not_found"), show_alert=True)
        return
    if game.creator_id != user_id:
        await callback.answer(t(lang, "only_organizer"), show_alert=True)
        return
    if game.status != "open":
        await callback.answer(t(lang, "game_not_open"), show_alert=True)
        return

    participants = await db.get_participants(game_id)
    if len(participants) < 2:
        await callback.answer(
            t(lang, "draw_need_more", count=len(participants)),
            show_alert=True,
        )
        return

    two_note = t(lang, "two_player_note") if len(participants) == 2 else ""
    await _safe_edit(
        callback,
        t(
            lang,
            "draw_confirm_text",
            title=escape(game.title),
            count=len(participants),
            two_player_note=two_note,
        ),
        reply_markup=confirm_draw_kb(game_id, lang),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("game:draw_run:"))
async def cb_draw_run(callback: CallbackQuery, db: Database, bot: Bot) -> None:
    game_id = int(callback.data.split(":")[2])
    user_id = callback.from_user.id
    lang = await db.get_user_lang(user_id)

    game = await db.get_game_by_id(game_id)
    if game is None:
        await callback.answer(t(lang, "game_not_found"), show_alert=True)
        return
    if game.creator_id != user_id:
        await callback.answer(t(lang, "only_organizer"), show_alert=True)
        return
    if game.status != "open":
        await callback.answer(t(lang, "game_not_open"), show_alert=True)
        return

    participants = await db.get_participants(game_id)
    if len(participants) < 2:
        await callback.answer(
            t(lang, "draw_need_more", count=len(participants)),
            show_alert=True,
        )
        return

    assignments = generate_assignments([p.user_id for p in participants])
    saved = await db.save_draw(game_id, assignments)
    if not saved:
        await callback.answer(t(lang, "game_not_open"), show_alert=True)
        return

    by_user = {p.user_id: p for p in participants}
    sent_count = 0
    failed_names: List[str] = []

    for santa in participants:
        recipient = by_user[assignments[santa.user_id]]
        santa_lang = await db.get_user_lang(santa.user_id)
        budget_text = escape(game.budget) if game.budget else t(santa_lang, "not_specified")
        date_text = format_date_display(game.exchange_date, santa_lang)
        wish_text = format_wishlist_display(
            recipient.wishlist,
            recipient.wishlist_photo_id,
            santa_lang,
        )

        msg_text = t(
            santa_lang,
            "assignment_message",
            title=escape(game.title),
            recipient_name=escape(recipient.display_name),
            recipient_wishlist=wish_text,
            budget=budget_text,
            exchange_date=date_text,
        )
        try:
            if recipient.wishlist_photo_id and len(msg_text) <= 1024:
                await bot.send_photo(
                    santa.user_id,
                    photo=recipient.wishlist_photo_id,
                    caption=msg_text,
                    reply_markup=assignment_actions_kb(
                        game_id, False, santa_lang, has_wish_photo=False
                    ),
                )
            elif recipient.wishlist_photo_id:
                await bot.send_photo(santa.user_id, photo=recipient.wishlist_photo_id)
                await bot.send_message(
                    santa.user_id,
                    msg_text,
                    reply_markup=assignment_actions_kb(
                        game_id, False, santa_lang, has_wish_photo=True
                    ),
                )
            else:
                await bot.send_message(
                    santa.user_id,
                    msg_text,
                    reply_markup=assignment_actions_kb(
                        game_id, False, santa_lang, has_wish_photo=False
                    ),
                )
            sent_count += 1
        except TelegramAPIError as exc:
            logger.warning("Failed to send draw result to %s: %s", santa.user_id, exc)
            failed_names.append(escape(santa.display_name))

    summary = t(lang, "draw_done_organizer", sent=sent_count, total=len(participants))
    if failed_names:
        summary += t(lang, "draw_failed_some", names=", ".join(failed_names))

    await _safe_edit(callback, summary, reply_markup=back_to_game_kb(game_id, lang))
    await callback.answer()


# ---------- Recipient Card & Gift Status ----------


async def _render_recipient_card(
    db: Database,
    game_id: int,
    user_id: int,
    lang: str,
) -> tuple[str, bool, bool] | None:
    game = await db.get_game_by_id(game_id)
    participant = await db.get_participant(game_id, user_id)
    recipient = await db.get_recipient_for_santa(game_id, user_id)
    if game is None or participant is None or recipient is None:
        return None

    budget_text = escape(game.budget) if game.budget else t(lang, "not_specified")
    date_text = format_date_display(game.exchange_date, lang)
    wish_text = format_wishlist_display(
        recipient.wishlist,
        recipient.wishlist_photo_id,
        lang,
    )
    gift_status_line = (
        t(lang, "gift_status_ready")
        if participant.gift_ready
        else t(lang, "gift_status_pending")
    )

    text = t(
        lang,
        "recipient_card",
        title=escape(game.title),
        recipient_name=escape(recipient.display_name),
        recipient_wishlist=wish_text,
        budget=budget_text,
        exchange_date=date_text,
        gift_status_line=gift_status_line,
    )
    return text, participant.gift_ready, bool(recipient.wishlist_photo_id)


@router.callback_query(F.data.startswith("game:recipient:"))
async def cb_view_recipient(callback: CallbackQuery, db: Database) -> None:
    game_id = int(callback.data.split(":")[2])
    user_id = callback.from_user.id
    lang = await db.get_user_lang(user_id)

    rendered = await _render_recipient_card(db, game_id, user_id, lang)
    if rendered is None:
        await callback.answer(t(lang, "game_not_started"), show_alert=True)
        return

    text, gift_ready, has_wish_photo = rendered
    await _safe_edit(
        callback,
        text,
        reply_markup=assignment_actions_kb(
            game_id, gift_ready, lang, has_wish_photo=has_wish_photo
        ),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("game:recipient_photo:"))
async def cb_view_recipient_photo(callback: CallbackQuery, db: Database) -> None:
    game_id = int(callback.data.split(":")[2])
    user_id = callback.from_user.id
    lang = await db.get_user_lang(user_id)

    game = await db.get_game_by_id(game_id)
    recipient = await db.get_recipient_for_santa(game_id, user_id)
    if game is None or recipient is None or not recipient.wishlist_photo_id:
        await callback.answer(t(lang, "no_wishlist"), show_alert=True)
        return

    caption = t(
        lang,
        "wish_photo_caption",
        name=escape(recipient.display_name),
        title=escape(game.title),
    )
    if recipient.wishlist:
        caption = f"{caption}\n\n📝 {escape(recipient.wishlist)}"
    if callback.message:
        await callback.message.answer_photo(
            photo=recipient.wishlist_photo_id,
            caption=caption[:1024],
        )
    await callback.answer()


@router.callback_query(F.data.startswith("game:toggle_gift:"))
async def cb_toggle_gift_room(callback: CallbackQuery, db: Database, bot: Bot) -> None:
    game_id = int(callback.data.split(":")[2])
    user_id = callback.from_user.id
    lang = await db.get_user_lang(user_id)

    new_status = await db.toggle_gift_ready(game_id, user_id)
    if new_status is None:
        await callback.answer(t(lang, "game_not_found"), show_alert=True)
        return

    game = await db.get_game_by_id(game_id)
    participant = await db.get_participant(game_id, user_id)
    if game and participant:
        text, count = await render_game_room(bot, db, game, participant, lang)
        await _safe_edit(
            callback,
            text,
            reply_markup=game_room_kb(game, participant, count, lang),
        )

    toast = t(lang, "gift_marked_ready") if new_status else t(lang, "gift_marked_pending")
    await callback.answer(toast)


@router.callback_query(F.data.startswith("game:toggle_gift_card:"))
async def cb_toggle_gift_card(callback: CallbackQuery, db: Database) -> None:
    game_id = int(callback.data.split(":")[2])
    user_id = callback.from_user.id
    lang = await db.get_user_lang(user_id)

    new_status = await db.toggle_gift_ready(game_id, user_id)
    if new_status is None:
        await callback.answer(t(lang, "game_not_found"), show_alert=True)
        return

    rendered = await _render_recipient_card(db, game_id, user_id, lang)
    if rendered is not None and callback.message:
        text, gift_ready, has_wish_photo = rendered
        if callback.message.photo:
            kb = assignment_actions_kb(game_id, gift_ready, lang, has_wish_photo=False)
            try:
                if len(text) <= 1024:
                    await callback.message.edit_caption(caption=text, reply_markup=kb)
                else:
                    await callback.message.edit_reply_markup(reply_markup=kb)
            except TelegramBadRequest as exc:
                if "message is not modified" not in str(exc).lower():
                    raise
        else:
            await _safe_edit(
                callback,
                text,
                reply_markup=assignment_actions_kb(
                    game_id, gift_ready, lang, has_wish_photo=has_wish_photo
                ),
            )

    toast = t(lang, "gift_marked_ready") if new_status else t(lang, "gift_marked_pending")
    await callback.answer(toast)


# ---------- Organizer Gift Progress ----------


@router.callback_query(F.data.startswith("game:progress:"))
async def cb_gift_progress(callback: CallbackQuery, db: Database) -> None:
    game_id = int(callback.data.split(":")[2])
    user_id = callback.from_user.id
    lang = await db.get_user_lang(user_id)

    game = await db.get_game_by_id(game_id)
    if game is None:
        await callback.answer(t(lang, "game_not_found"), show_alert=True)
        return
    if game.creator_id != user_id:
        await callback.answer(t(lang, "only_organizer"), show_alert=True)
        return

    participants = await db.get_participants(game_id)
    ready_count = sum(1 for p in participants if p.gift_ready)
    lines = [
        f"{'✅' if p.gift_ready else '⏳'} {escape(p.display_name)}"
        for p in participants
    ]

    await _safe_edit(
        callback,
        t(
            lang,
            "gift_progress_report",
            title=escape(game.title),
            ready=ready_count,
            total=len(participants),
            lines="\n".join(lines),
        ),
        reply_markup=back_to_game_kb(game_id, lang),
    )
    await callback.answer()


# ---------- Finish & Optional Reveal ----------


@router.callback_query(F.data.startswith("game:finish_ask:"))
async def cb_finish_ask(callback: CallbackQuery, db: Database) -> None:
    game_id = int(callback.data.split(":")[2])
    user_id = callback.from_user.id
    lang = await db.get_user_lang(user_id)

    game = await db.get_game_by_id(game_id)
    if game is None:
        await callback.answer(t(lang, "game_not_found"), show_alert=True)
        return
    if game.creator_id != user_id:
        await callback.answer(t(lang, "only_organizer"), show_alert=True)
        return

    await _safe_edit(
        callback,
        t(lang, "finish_confirm_text", title=escape(game.title)),
        reply_markup=finish_game_kb(game_id, lang),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("game:finish_run:"))
async def cb_finish_run(callback: CallbackQuery, db: Database, bot: Bot) -> None:
    parts = callback.data.split(":")
    game_id = int(parts[2])
    mode = parts[3]  # 'reveal' | 'quiet'
    user_id = callback.from_user.id
    lang = await db.get_user_lang(user_id)

    game = await db.get_game_by_id(game_id)
    if game is None:
        await callback.answer(t(lang, "game_not_found"), show_alert=True)
        return
    if game.creator_id != user_id:
        await callback.answer(t(lang, "only_organizer"), show_alert=True)
        return

    await db.finish_game(game_id)

    if mode == "reveal":
        pairings = await db.get_all_pairings(game_id)
        reveal_lines = [
            f"🎅 <b>{escape(santa.display_name)}</b> ➡️ 🎁 <b>{escape(recipient.display_name)}</b>"
            for santa, recipient in pairings
        ]
        lines_text = "\n".join(reveal_lines)

        participants = await db.get_participants(game_id)
        for p in participants:
            try:
                p_lang = await db.get_user_lang(p.user_id)
                await bot.send_message(
                    p.user_id,
                    t(
                        p_lang,
                        "reveal_broadcast",
                        title=escape(game.title),
                        lines=lines_text,
                    ),
                )
            except TelegramAPIError as exc:
                logger.warning("Failed to send reveal to %s: %s", p.user_id, exc)

        await _safe_edit(
            callback,
            t(lang, "reveal_broadcast", title=escape(game.title), lines=lines_text),
            reply_markup=back_to_game_kb(game_id, lang),
        )
    else:
        await _safe_edit(
            callback,
            t(lang, "game_finished_quiet", title=escape(game.title)),
            reply_markup=back_to_game_kb(game_id, lang),
        )

    await callback.answer()
