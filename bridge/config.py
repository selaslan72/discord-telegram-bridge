from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(slots=True)
class Route:
    discord_channel_id: int
    telegram_chat_id: int
    allow_bot_messages: bool = False
    keyword_filters: list[str] | None = None
    require_everyone_or_here: bool = False

    @classmethod
    def from_dict(cls, payload: dict) -> "Route":
        return cls(
            discord_channel_id=int(payload["discord_channel_id"]),
            telegram_chat_id=int(payload["telegram_chat_id"]),
            allow_bot_messages=bool(payload.get("allow_bot_messages", False)),
            keyword_filters=[str(item).lower() for item in payload.get("keyword_filters", [])],
            require_everyone_or_here=bool(payload.get("require_everyone_or_here", False)),
        )


@dataclass(slots=True)
class Settings:
    discord_bot_token: str
    telegram_bot_token: str
    routes_file: Path
    log_level: str

    @classmethod
    def load(cls) -> "Settings":
        load_dotenv()
        discord_bot_token = os.getenv("DISCORD_BOT_TOKEN", "").strip()
        telegram_bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
        routes_file = Path(os.getenv("ROUTES_FILE", "config/routes.json")).expanduser()
        log_level = os.getenv("LOG_LEVEL", "INFO").upper()

        if not discord_bot_token:
            raise ValueError("DISCORD_BOT_TOKEN is required")
        if not telegram_bot_token:
            raise ValueError("TELEGRAM_BOT_TOKEN is required")

        return cls(
            discord_bot_token=discord_bot_token,
            telegram_bot_token=telegram_bot_token,
            routes_file=routes_file,
            log_level=log_level,
        )


def load_routes(path: Path) -> list[Route]:
    if not path.exists():
        raise FileNotFoundError(f"Routes file not found: {path}")

    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError("Routes file must contain a JSON array")

    return [Route.from_dict(item) for item in raw]

