from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(slots=True)
class Route:
    id: int | None
    discord_channel_id: int
    telegram_chat_id: int
    allow_bot_messages: bool = False
    keyword_filters: list[str] | None = None
    require_everyone_or_here: bool = False


@dataclass(slots=True)
class Settings:
    discord_bot_token: str
    telegram_bot_token: str
    database_path: Path
    admin_chat_ids: set[int]
    log_level: str

    @classmethod
    def load(cls) -> "Settings":
        load_dotenv()
        discord_bot_token = os.getenv("DISCORD_BOT_TOKEN", "").strip()
        telegram_bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
        database_path = Path(os.getenv("DATABASE_PATH", "data/bridge.db")).expanduser()
        admin_chat_ids = {
            int(item.strip())
            for item in os.getenv("ADMIN_CHAT_IDS", "").split(",")
            if item.strip()
        }
        log_level = os.getenv("LOG_LEVEL", "INFO").upper()

        if not discord_bot_token:
            raise ValueError("DISCORD_BOT_TOKEN is required")
        if not telegram_bot_token:
            raise ValueError("TELEGRAM_BOT_TOKEN is required")

        return cls(
            discord_bot_token=discord_bot_token,
            telegram_bot_token=telegram_bot_token,
            database_path=database_path,
            admin_chat_ids=admin_chat_ids,
            log_level=log_level,
        )

