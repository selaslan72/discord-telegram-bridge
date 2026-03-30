from __future__ import annotations

import asyncio
import logging
import signal

from bridge.config import Settings, load_routes
from bridge.discord_client import DiscordRelayClient
from bridge.telegram_client import build_application


def configure_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level, logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )


async def run() -> None:
    settings = Settings.load()
    configure_logging(settings.log_level)
    routes = load_routes(settings.routes_file)
    telegram_app = await build_application(settings.telegram_bot_token)
    discord_client = DiscordRelayClient(telegram_app=telegram_app, routes=routes)

    stop_event = asyncio.Event()

    def _stop() -> None:
        stop_event.set()

    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, _stop)

    discord_task = asyncio.create_task(discord_client.start(settings.discord_bot_token))
    await stop_event.wait()

    await discord_client.close()
    if telegram_app.updater:
        await telegram_app.updater.stop()
    await telegram_app.stop()
    await telegram_app.shutdown()
    await discord_task


if __name__ == "__main__":
    asyncio.run(run())
