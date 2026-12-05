from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Config:
    bot_token: str
    db_path: Path
    database_url: str = ""
    reminder_check_interval: int = 600
    timezone: str = "Asia/Tashkent"


def load_config() -> Config:
    load_dotenv()

    bot_token = os.getenv("BOT_TOKEN", "").strip()
    if not bot_token or bot_token == "your_telegram_bot_token_here":
        raise RuntimeError(
            "BOT_TOKEN topilmadi! .env faylini yarating va @BotFather bergan tokenni kiriting."
        )

    db_path = Path(os.getenv("DB_PATH", "data/secret_santa.db"))
    database_url = os.getenv("DATABASE_URL", "").strip()
    reminder_check_interval = int(os.getenv("REMINDER_CHECK_INTERVAL", "600"))
    timezone = os.getenv("TIMEZONE", "Asia/Tashkent").strip() or "Asia/Tashkent"

    return Config(
        bot_token=bot_token,
        db_path=db_path,
        database_url=database_url,
        reminder_check_interval=max(60, reminder_check_interval),
        timezone=timezone,
    )
