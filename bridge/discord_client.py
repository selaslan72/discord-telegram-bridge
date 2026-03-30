from __future__ import annotations

import asyncio
import logging
from collections import defaultdict

import discord
from telegram.ext import Application

from bridge.config import Route
from bridge.formatter import format_discord_message
from bridge.store import RouteStore
from bridge.telegram_client import send_html

logger = logging.getLogger(__name__)


class DiscordRelayClient(discord.Client):
    def __init__(self, telegram_app: Application, store: RouteStore) -> None:
        intents = discord.Intents.default()
        intents.guilds = True
        intents.messages = True
        intents.message_content = True
        super().__init__(intents=intents)
        self.telegram_app = telegram_app
        self.store = store
        self.routes_by_channel: dict[int, list[Route]] = defaultdict(list)
        self._routes_lock = asyncio.Lock()

    async def on_ready(self) -> None:
        await self.refresh_routes()
        logger.info("Discord bot connected as %s", self.user)

    async def refresh_routes(self) -> None:
        routes_by_channel: dict[int, list[Route]] = defaultdict(list)
        for route in await self.store.list_routes():
            routes_by_channel[route.discord_channel_id].append(route)
        async with self._routes_lock:
            self.routes_by_channel = routes_by_channel
        logger.info("Loaded %s route(s) from database", sum(len(items) for items in routes_by_channel.values()))

    async def on_message(self, message: discord.Message) -> None:
        if message.author == self.user:
            return
        if not message.guild:
            return

        async with self._routes_lock:
            routes = list(self.routes_by_channel.get(message.channel.id, []))
        if not routes:
            return

        for route in routes:
            if not route.allow_bot_messages and message.author.bot:
                continue
            if route.require_everyone_or_here and not (message.mention_everyone or "@here" in message.content):
                continue
            if route.keyword_filters:
                lowered = message.content.lower()
                if not any(keyword in lowered for keyword in route.keyword_filters):
                    continue

            try:
                await send_html(self.telegram_app, route.telegram_chat_id, format_discord_message(message))
                logger.info(
                    "Relayed Discord message from channel %s to Telegram chat %s",
                    message.channel.id,
                    route.telegram_chat_id,
                )
            except Exception:
                logger.exception(
                    "Failed to relay Discord message from channel %s to Telegram chat %s",
                    message.channel.id,
                    route.telegram_chat_id,
                )
