from __future__ import annotations

import json
from pathlib import Path

import aiosqlite

from bridge.config import Route


def _normalize_keywords(keywords: list[str] | None) -> list[str]:
    if not keywords:
        return []
    return [item.strip().lower() for item in keywords if item.strip()]


class RouteStore:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path

    async def initialize(self) -> None:
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        async with aiosqlite.connect(self.database_path) as db:
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS routes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    discord_channel_id INTEGER NOT NULL,
                    telegram_chat_id INTEGER NOT NULL,
                    allow_bot_messages INTEGER NOT NULL DEFAULT 0,
                    keyword_filters TEXT NOT NULL DEFAULT '[]',
                    require_everyone_or_here INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            await db.commit()

    async def list_routes(self) -> list[Route]:
        async with aiosqlite.connect(self.database_path) as db:
            cursor = await db.execute(
                """
                SELECT id, discord_channel_id, telegram_chat_id, allow_bot_messages,
                       keyword_filters, require_everyone_or_here
                FROM routes
                ORDER BY id ASC
                """
            )
            rows = await cursor.fetchall()

        return [
            Route(
                id=row[0],
                discord_channel_id=row[1],
                telegram_chat_id=row[2],
                allow_bot_messages=bool(row[3]),
                keyword_filters=_normalize_keywords(json.loads(row[4])),
                require_everyone_or_here=bool(row[5]),
            )
            for row in rows
        ]

    async def add_route(
        self,
        discord_channel_id: int,
        telegram_chat_id: int,
        allow_bot_messages: bool = False,
        keyword_filters: list[str] | None = None,
        require_everyone_or_here: bool = False,
    ) -> Route:
        normalized_keywords = _normalize_keywords(keyword_filters)
        async with aiosqlite.connect(self.database_path) as db:
            cursor = await db.execute(
                """
                INSERT INTO routes (
                    discord_channel_id, telegram_chat_id, allow_bot_messages,
                    keyword_filters, require_everyone_or_here
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    discord_channel_id,
                    telegram_chat_id,
                    int(allow_bot_messages),
                    json.dumps(normalized_keywords),
                    int(require_everyone_or_here),
                ),
            )
            await db.commit()
            route_id = cursor.lastrowid

        return Route(
            id=route_id,
            discord_channel_id=discord_channel_id,
            telegram_chat_id=telegram_chat_id,
            allow_bot_messages=allow_bot_messages,
            keyword_filters=normalized_keywords,
            require_everyone_or_here=require_everyone_or_here,
        )

    async def delete_route(self, route_id: int) -> bool:
        async with aiosqlite.connect(self.database_path) as db:
            cursor = await db.execute("DELETE FROM routes WHERE id = ?", (route_id,))
            await db.commit()
            return cursor.rowcount > 0
