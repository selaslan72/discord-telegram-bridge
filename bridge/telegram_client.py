from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from telegram import BotCommand, Update
from telegram.constants import ParseMode
from telegram.ext import Application, CommandHandler, ContextTypes

from bridge.config import Settings
from bridge.store import RouteStore

if TYPE_CHECKING:
    from bridge.discord_client import DiscordRelayClient

logger = logging.getLogger(__name__)


def _is_admin(chat_id: int, settings: Settings) -> bool:
    return not settings.admin_chat_ids or chat_id in settings.admin_chat_ids


async def _require_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    settings: Settings = context.application.bot_data["settings"]
    chat = update.effective_chat
    if not chat:
        return False
    if _is_admin(chat.id, settings):
        return True
    if update.message:
        await update.message.reply_text("Bu chat admin listesinde degil.")
    return False


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "Bridge aktif. Yonetim komutlari icin /help kullanabilirsin."
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "\n".join(
                [
                    "/start - durum mesaji",
                    "/health - saglik kontrolu",
                    "/routes - mevcut route'lari listele",
                    "/addroute <discord_channel_id> [telegram_chat_id] [keywords] - route ekle",
                    "/delroute <route_id> - route sil",
                    "/reload - Discord route cache yenile",
                ]
            )
        )


async def health_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text("OK")


async def routes_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await _require_admin(update, context):
        return
    store: RouteStore = context.application.bot_data["store"]
    routes = await store.list_routes()
    if not update.message:
        return
    if not routes:
        await update.message.reply_text("Henuz route yok.")
        return

    lines = []
    for route in routes:
        keywords = ",".join(route.keyword_filters or []) or "-"
        lines.append(
            f"#{route.id} dc={route.discord_channel_id} tg={route.telegram_chat_id} "
            f"bots={int(route.allow_bot_messages)} everyone={int(route.require_everyone_or_here)} "
            f"keywords={keywords}"
        )
    await update.message.reply_text("\n".join(lines))


async def add_route_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await _require_admin(update, context):
        return
    if not update.message:
        return
    if not context.args:
        await update.message.reply_text(
            "Kullanim: /addroute <discord_channel_id> [telegram_chat_id] [keyword1,keyword2]"
        )
        return

    try:
        discord_channel_id = int(context.args[0])
        if len(context.args) >= 2:
            telegram_chat_id = int(context.args[1])
            keyword_arg_index = 2
        else:
            telegram_chat_id = update.effective_chat.id
            keyword_arg_index = 1
        keywords = []
        if len(context.args) > keyword_arg_index:
            keywords = [item for item in context.args[keyword_arg_index].split(",") if item.strip()]
    except ValueError:
        await update.message.reply_text("Channel ID ve chat ID sayi olmali.")
        return

    store: RouteStore = context.application.bot_data["store"]
    discord_client: DiscordRelayClient = context.application.bot_data["discord_client"]
    route = await store.add_route(
        discord_channel_id=discord_channel_id,
        telegram_chat_id=telegram_chat_id,
        keyword_filters=keywords,
    )
    await discord_client.refresh_routes()
    await update.message.reply_text(
        f"Route eklendi. id={route.id} dc={route.discord_channel_id} tg={route.telegram_chat_id}"
    )


async def delete_route_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await _require_admin(update, context):
        return
    if not update.message:
        return
    if len(context.args) != 1:
        await update.message.reply_text("Kullanim: /delroute <route_id>")
        return

    try:
        route_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("route_id sayi olmali.")
        return

    store: RouteStore = context.application.bot_data["store"]
    discord_client: DiscordRelayClient = context.application.bot_data["discord_client"]
    deleted = await store.delete_route(route_id)
    if deleted:
        await discord_client.refresh_routes()
        await update.message.reply_text(f"Route silindi: {route_id}")
    else:
        await update.message.reply_text(f"Route bulunamadi: {route_id}")


async def reload_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not await _require_admin(update, context):
        return
    if update.message:
        discord_client: DiscordRelayClient = context.application.bot_data["discord_client"]
        await discord_client.refresh_routes()
        await update.message.reply_text("Route cache yenilendi.")


async def build_application(token: str, settings: Settings, store: RouteStore) -> Application:
    application = Application.builder().token(token).build()
    application.bot_data["settings"] = settings
    application.bot_data["store"] = store
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("health", health_command))
    application.add_handler(CommandHandler("routes", routes_command))
    application.add_handler(CommandHandler("addroute", add_route_command))
    application.add_handler(CommandHandler("delroute", delete_route_command))
    application.add_handler(CommandHandler("reload", reload_command))
    await application.initialize()
    await application.start()
    if application.updater:
        await application.updater.start_polling()
    await application.bot.set_my_commands(
        [
            BotCommand("start", "Bridge durum mesaji"),
            BotCommand("help", "Komut listesi"),
            BotCommand("health", "Bot saglik kontrolu"),
            BotCommand("routes", "Route listesi"),
            BotCommand("addroute", "Yeni route ekle"),
            BotCommand("delroute", "Route sil"),
            BotCommand("reload", "Route cache yenile"),
        ]
    )
    logger.info("Telegram bot started")
    return application


async def send_html(application: Application, chat_id: int, text: str) -> None:
    await application.bot.send_message(chat_id=chat_id, text=text[:4000], parse_mode=ParseMode.HTML)
