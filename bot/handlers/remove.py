from telegram import Update
from telegram.ext import ContextTypes
from bot.services.tracking_service import ensure_user, remove_tracked_product


async def remove_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.effective_user:
        return

    text = update.message.text or ""
    parts = text.split(maxsplit=1)
    if len(parts) < 2:
        await update.message.reply_text("Usage: /remove <id or url>")
        return

    identifier = parts[1].strip()
    user_id = await ensure_user(update.effective_user)
    removed = await remove_tracked_product(user_id, identifier)

    if not removed:
        await update.message.reply_text("No matching tracked product found.")
        return

    await update.message.reply_text(f"Stopped tracking: {removed.title}")
