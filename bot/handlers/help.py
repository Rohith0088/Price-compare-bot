from telegram import Update
from telegram.ext import ContextTypes


async def help_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = (
        "Available commands:\n"
        "/start - Welcome message\n"
        "/help - Show this help\n"
        "/track <url1> [url2 ...] - Track product price\n"
        "/list - List your tracked products\n"
        "/remove <id or url> - Stop tracking a product\n"
        "/history <id> - View price history chart\n"
        "/compare <url1> <url2> - Compare prices without saving"
    )

    if update.message:
        await update.message.reply_text(message)
