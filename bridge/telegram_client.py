from __future__ import annotations

import logging

from telegram import BotCommand
from telegram.constants import ParseMode
from telegram.ext import Application, CommandHandler, ContextTypes

logger = logging.getLogger(__name__)


async def start_command(update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text("Bridge aktif. Discord mesajlari bu bota iletilecek.")


async def health_command(update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text("OK")


async def build_application(token: str) -> Application:
    application = Application.builder().token(token).build()
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("health", health_command))
    await application.initialize()
    await application.start()
    if application.updater:
        await application.updater.start_polling()
    await application.bot.set_my_commands(
        [
            BotCommand("start", "Bridge durum mesaji"),
            BotCommand("health", "Bot saglik kontrolu"),
        ]
    )
    logger.info("Telegram bot started")
    return application


async def send_html(application: Application, chat_id: int, text: str) -> None:
    await application.bot.send_message(chat_id=chat_id, text=text[:4000], parse_mode=ParseMode.HTML)
