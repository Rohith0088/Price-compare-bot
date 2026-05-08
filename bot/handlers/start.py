from telegram import Update
from telegram.ext import ContextTypes
from bot.services.tracking_service import ensure_user


async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_user:
        await ensure_user(update.effective_user)

    message = (
        "Welcome to the Ecommerce Price Tracker Bot.\n\n"
        "Send /track followed by a product URL to start tracking prices.\n"
        "Use /help to see all commands."
    )

    if update.message:
        await update.message.reply_text(message)
