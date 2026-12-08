from __future__ import annotations

from typing import List

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup

from bot.database import Game, Participant
from bot.i18n import t


def main_menu_kb(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=t(lang, "btn_new_game")),
                KeyboardButton(text=t(lang, "btn_join_game")),
            ],
            [
                KeyboardButton(text=t(lang, "btn_my_games")),
                KeyboardButton(text=t(lang, "btn_lang")),
            ],
        ],
        resize_keyboard=True,
    )


def lang_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇺🇿 O‘zbekcha", callback_data="lang:uz"),
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
                InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en"),
            ]
        ]
    )


def cancel_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "btn_cancel"), callback_data="fsm:cancel")]
        ]
    )


def skip_or_cancel_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=t(lang, "btn_skip"), callback_data="fsm:skip"),
                InlineKeyboardButton(text=t(lang, "btn_cancel"), callback_data="fsm:cancel"),
            ]
        ]
    )


def name_or_cancel_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_use_tg_name"),
                    callback_data="fsm:use_tg_name",
                )
            ],
            [InlineKeyboardButton(text=t(lang, "btn_cancel"), callback_data="fsm:cancel")],
        ]
    )


def games_list_kb(games: List[Game], lang: str) -> InlineKeyboardMarkup:
    status_icon = {
        "open": "🟡",
        "started": "🟢",
        "finished": "🏁",
    }
    rows = []
    for game in games:
        icon = status_icon.get(game.status, "🎄")
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"{icon} {game.title}",
                    callback_data=f"game:open:{game.id}",
                )
            ]
        )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def game_room_kb(
    game: Game,
    participant: Participant,
    participants_count: int,
    lang: str,
) -> InlineKeyboardMarkup:
    is_organizer = game.creator_id == participant.user_id
    rows: List[List[InlineKeyboardButton]] = []

    if game.status == "started":
        rows.append(
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_my_recipient"),
                    callback_data=f"game:recipient:{game.id}",
                )
            ]
        )
        gift_btn_key = "btn_unmark_ready" if participant.gift_ready else "btn_mark_ready"
        rows.append(
            [
                InlineKeyboardButton(
                    text=t(lang, gift_btn_key),
                    callback_data=f"game:toggle_gift:{game.id}",
                )
            ]
        )
        rows.append(
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_msg_recipient"),
                    callback_data=f"anon:to_recipient:{game.id}",
                ),
                InlineKeyboardButton(
                    text=t(lang, "btn_msg_santa"),
                    callback_data=f"anon:to_santa:{game.id}",
                ),
            ]
        )

    rows.append(
        [
            InlineKeyboardButton(
                text=t(lang, "btn_participants", count=participants_count),
                callback_data=f"game:players:{game.id}",
            ),
            InlineKeyboardButton(
                text=t(lang, "btn_refresh"),
                callback_data=f"game:open:{game.id}",
            ),
        ]
    )

    if game.status in ("open", "started"):
        rows.append(
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_edit_wishlist"),
                    callback_data=f"game:edit_wish:{game.id}",
                ),
                InlineKeyboardButton(
                    text=t(lang, "btn_edit_name"),
                    callback_data=f"game:edit_name:{game.id}",
                ),
            ]
        )

    if is_organizer and game.status == "open":
        rows.append(
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_start_draw"),
                    callback_data=f"game:draw_ask:{game.id}",
                )
            ]
        )
        rows.append(
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_delete_game"),
                    callback_data=f"game:delete_ask:{game.id}",
                )
            ]
        )
    elif is_organizer and game.status == "started":
        rows.append(
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_gift_progress"),
                    callback_data=f"game:progress:{game.id}",
                ),
                InlineKeyboardButton(
                    text=t(lang, "btn_finish_game"),
                    callback_data=f"game:finish_ask:{game.id}",
                ),
            ]
        )
    elif not is_organizer and game.status == "open":
        rows.append(
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_leave_game"),
                    callback_data=f"game:leave:{game.id}",
                )
            ]
        )

    rows.append(
        [
            InlineKeyboardButton(
                text=t(lang, "btn_back"),
                callback_data="game:list",
            )
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def confirm_draw_kb(game_id: int, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_confirm_draw"),
                    callback_data=f"game:draw_run:{game_id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_back"),
                    callback_data=f"game:open:{game_id}",
                )
            ],
        ]
    )


def confirm_delete_kb(game_id: int, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_confirm_delete"),
                    callback_data=f"game:delete_run:{game_id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_back"),
                    callback_data=f"game:open:{game_id}",
                )
            ],
        ]
    )


def finish_game_kb(game_id: int, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_finish_reveal"),
                    callback_data=f"game:finish_run:{game_id}:reveal",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_finish_quiet"),
                    callback_data=f"game:finish_run:{game_id}:quiet",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_back"),
                    callback_data=f"game:open:{game_id}",
                )
            ],
        ]
    )


def assignment_actions_kb(
    game_id: int,
    gift_ready: bool,
    lang: str,
    has_wish_photo: bool = False,
) -> InlineKeyboardMarkup:
    gift_btn_key = "btn_unmark_ready" if gift_ready else "btn_mark_ready"
    rows: List[List[InlineKeyboardButton]] = []
    if has_wish_photo:
        rows.append(
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_view_wish_photo"),
                    callback_data=f"game:recipient_photo:{game_id}",
                )
            ]
        )
    rows.extend(
        [
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_msg_recipient"),
                    callback_data=f"anon:to_recipient:{game_id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, gift_btn_key),
                    callback_data=f"game:toggle_gift_card:{game_id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_back"),
                    callback_data=f"game:open:{game_id}",
                )
            ],
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def back_to_game_kb(game_id: int, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_back"),
                    callback_data=f"game:open:{game_id}",
                )
            ]
        ]
    )


def reply_to_santa_kb(game_id: int, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_reply_santa"),
                    callback_data=f"anon:to_santa:{game_id}",
                )
            ]
        ]
    )


def reply_to_recipient_kb(game_id: int, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_reply_recipient"),
                    callback_data=f"anon:to_recipient:{game_id}",
                )
            ]
        ]
    )


# ---------- Admin Keyboards ----------


def admin_menu_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "admin_btn_stats"),
                    callback_data="admin:stats",
                ),
                InlineKeyboardButton(
                    text=t(lang, "admin_btn_broadcast"),
                    callback_data="admin:broadcast",
                ),
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "admin_btn_games"),
                    callback_data="admin:games",
                ),
                InlineKeyboardButton(
                    text=t(lang, "admin_btn_users"),
                    callback_data="admin:users",
                ),
            ],
        ]
    )


def admin_back_kb(lang: str, refresh_cb: str = "") -> InlineKeyboardMarkup:
    row: List[InlineKeyboardButton] = []
    if refresh_cb:
        row.append(
            InlineKeyboardButton(
                text=t(lang, "btn_refresh"),
                callback_data=refresh_cb,
            )
        )
    row.append(
        InlineKeyboardButton(
            text=t(lang, "btn_back"),
            callback_data="admin:menu",
        )
    )
    return InlineKeyboardMarkup(inline_keyboard=[row])


def admin_broadcast_audience_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "admin_aud_all"),
                    callback_data="admin:bc_aud:all",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "admin_aud_active"),
                    callback_data="admin:bc_aud:active",
                )
            ],
            [
                InlineKeyboardButton(
                    text="🇺🇿 UZ",
                    callback_data="admin:bc_aud:uz",
                ),
                InlineKeyboardButton(
                    text="🇷🇺 RU",
                    callback_data="admin:bc_aud:ru",
                ),
                InlineKeyboardButton(
                    text="🇬🇧 EN",
                    callback_data="admin:bc_aud:en",
                ),
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_back"),
                    callback_data="admin:menu",
                )
            ],
        ]
    )


def admin_broadcast_confirm_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "admin_btn_send_now"),
                    callback_data="admin:bc_send",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_cancel"),
                    callback_data="admin:bc_cancel",
                )
            ],
        ]
    )


def admin_games_kb(games: List[tuple[Game, int]], lang: str) -> InlineKeyboardMarkup:
    status_icon = {"open": "🟡", "started": "🟢", "finished": "🏁"}
    rows: List[List[InlineKeyboardButton]] = []
    for game, count in games:
        icon = status_icon.get(game.status, "🎄")
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"{icon} {game.title} ({count}) [{game.code}]",
                    callback_data=f"admin:game_del_ask:{game.id}",
                )
            ]
        )
    rows.append(
        [
            InlineKeyboardButton(
                text=t(lang, "btn_refresh"),
                callback_data="admin:games",
            ),
            InlineKeyboardButton(
                text=t(lang, "btn_back"),
                callback_data="admin:menu",
            ),
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_confirm_delete_game_kb(game_id: int, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_confirm_delete"),
                    callback_data=f"admin:game_del_run:{game_id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_back"),
                    callback_data="admin:games",
                )
            ],
        ]
    )
