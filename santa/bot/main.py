from __future__ import annotations

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from bot.config import load_config
from bot.database import Database
from bot.handlers import register_handlers
from bot.scheduler import reminder_loop

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


async def set_bot_commands(bot: Bot) -> None:
    commands = [
        BotCommand(command="start", description="Boshlash / Start"),
        BotCommand(command="newgame", description="Yangi o‘yin yaratish"),
        BotCommand(command="join", description="Kod bilan qo‘shilish"),
        BotCommand(command="games", description="Mening o‘yinlarim"),
        BotCommand(command="lang", description="Tilni o‘zgartirish (UZ/RU/EN)"),
        BotCommand(command="cancel", description="Joriy amalni bekor qilish"),
    ]
    await bot.set_my_commands(commands)


async def run_bot() -> None:
    config = load_config()
    db = Database(config.db_path)
    await db.init()

    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage(), db=db, config=config)
    register_handlers(dp)

    await set_bot_commands(bot)
    reminder_task = asyncio.create_task(
        reminder_loop(bot, db, config.timezone, config.reminder_check_interval)
    )

    try:
        logger.info("Secret Santa bot ishga tushdi!")
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        reminder_task.cancel()
        try:
            await reminder_task
        except asyncio.CancelledError:
            pass
        await bot.session.close()


def main() -> None:
    try:
        asyncio.run(run_bot())
    except KeyboardInterrupt:
        logger.info("Bot to‘xtatildi.")


if __name__ == "__main__":
    main()
