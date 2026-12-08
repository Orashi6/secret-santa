from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import FrozenSet

from dotenv import load_dotenv


def parse_admin_ids(raw: str) -> FrozenSet[int]:
    ids = set()
    for part in raw.replace(";", ",").split(","):
        cleaned = part.strip()
        if cleaned.isdigit():
            ids.add(int(cleaned))
    return frozenset(ids)


@dataclass(frozen=True)
class Config:
    bot_token: str
    db_path: Path
    database_url: str = ""
    admin_ids: FrozenSet[int] = field(default_factory=frozenset)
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
    admin_ids = parse_admin_ids(os.getenv("ADMIN_IDS", ""))
    reminder_check_interval = int(os.getenv("REMINDER_CHECK_INTERVAL", "600"))
    timezone = os.getenv("TIMEZONE", "Asia/Tashkent").strip() or "Asia/Tashkent"

    return Config(
        bot_token=bot_token,
        db_path=db_path,
        database_url=database_url,
        admin_ids=admin_ids,
        reminder_check_interval=max(60, reminder_check_interval),
        timezone=timezone,
    )
