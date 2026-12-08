from __future__ import annotations

from aiogram import Dispatcher

from bot.handlers import admin, anonymous_chat, game_create, game_join, game_manage, start


def register_handlers(dp: Dispatcher) -> None:
    dp.include_router(start.router)
    dp.include_router(admin.router)
    dp.include_router(game_create.router)
    dp.include_router(game_join.router)
    dp.include_router(game_manage.router)
    dp.include_router(anonymous_chat.router)
