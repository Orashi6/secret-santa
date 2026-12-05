from __future__ import annotations

import asyncio
import logging
import os
from typing import Optional

from aiohttp import web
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


async def start_health_server() -> Optional[web.AppRunner]:
    """
    Bind a minimal HTTP server on 0.0.0.0:$PORT when PORT is set
    (needed for Render / Railway Web Services).
    """
    port_raw = os.getenv("PORT", "").strip()
    if not port_raw:
        return None

    port = int(port_raw)

    async def handle_health(_request: web.Request) -> web.Response:
        return web.Response(text="Secret Santa bot is running")

    app = web.Application()
    app.router.add_get("/", handle_health)
    app.router.add_get("/health", handle_health)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, host="0.0.0.0", port=port)
    await site.start()
    logger.info("Health server listening on 0.0.0.0:%s", port)
    return runner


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
    db = Database(config.db_path, database_url=config.database_url)
    await db.init()

    health_runner = await start_health_server()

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
        await db.close()
        if health_runner is not None:
            await health_runner.cleanup()


def main() -> None:
    try:
        asyncio.run(run_bot())
    except KeyboardInterrupt:
        logger.info("Bot to‘xtatildi.")


if __name__ == "__main__":
    main()
