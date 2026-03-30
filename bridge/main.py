from __future__ import annotations

import asyncio
import logging
import signal

from bridge.config import Settings
from bridge.discord_client import DiscordRelayClient
from bridge.store import RouteStore
from bridge.telegram_client import build_application


def configure_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level, logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)


async def run() -> None:
    settings = Settings.load()
    configure_logging(settings.log_level)
    store = RouteStore(settings.database_path)
    await store.initialize()
    telegram_app = await build_application(settings.telegram_bot_token, settings, store)
    discord_client = DiscordRelayClient(telegram_app=telegram_app, store=store)
    telegram_app.bot_data["discord_client"] = discord_client

    stop_event = asyncio.Event()

    def _stop() -> None:
        stop_event.set()

    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, _stop)

    discord_task = asyncio.create_task(discord_client.start(settings.discord_bot_token))
    def _report_discord_task(task: asyncio.Task) -> None:
        try:
            exc = task.exception()
        except asyncio.CancelledError:
            logging.getLogger(__name__).info("Discord task cancelled")
            return
        if exc:
            logging.getLogger(__name__).exception("Discord task failed", exc_info=exc)

    discord_task.add_done_callback(_report_discord_task)
    await stop_event.wait()

    await discord_client.close()
    if telegram_app.updater:
        await telegram_app.updater.stop()
    await telegram_app.stop()
    await telegram_app.shutdown()
    await discord_task


if __name__ == "__main__":
    asyncio.run(run())
