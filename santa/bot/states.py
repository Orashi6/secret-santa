from __future__ import annotations

from aiogram.fsm.state import State, StatesGroup


class CreateGameStates(StatesGroup):
    waiting_title = State()
    waiting_budget = State()
    waiting_date = State()
    waiting_name = State()
    waiting_wishlist = State()


class JoinGameStates(StatesGroup):
    waiting_code = State()
    waiting_name = State()
    waiting_wishlist = State()


class EditProfileStates(StatesGroup):
    waiting_wishlist = State()
    waiting_name = State()


class AnonChatStates(StatesGroup):
    waiting_message = State()


class AdminBroadcastStates(StatesGroup):
    waiting_content = State()
    confirming = State()
