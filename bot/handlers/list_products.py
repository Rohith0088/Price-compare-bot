from telegram import Update
from telegram.ext import ContextTypes
from bot.services.tracking_service import ensure_user, list_tracked_products
from bot.utils.text import format_list_item


async def list_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.effective_user:
        return

    user_id = await ensure_user(update.effective_user)
    products = await list_tracked_products(user_id)

    if not products:
        await update.message.reply_text("You are not tracking any products yet.")
        return

    lines = ["Your tracked products:"]
    for product in products:
        lines.append(format_list_item(product))

    await update.message.reply_text("\n".join(lines))
