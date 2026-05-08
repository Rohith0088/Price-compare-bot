import io
from telegram import Update
from telegram.ext import ContextTypes
from bot.services.tracking_service import ensure_user
from bot.services.history_service import get_history, build_price_chart
from bot.utils.price import format_price


async def history_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.effective_user:
        return

    text = update.message.text or ""
    parts = text.split(maxsplit=1)
    if len(parts) < 2 or not parts[1].isdigit():
        await update.message.reply_text("Usage: /history <id>")
        return

    user_id = await ensure_user(update.effective_user)
    product_id = int(parts[1])

    product, history = await get_history(user_id, product_id)
    if not product:
        await update.message.reply_text("Product not found.")
        return

    if not history:
        await update.message.reply_text("No price history yet.")
        return

    chart_bytes = await build_price_chart(product.title, history)
    caption = (
        f"Price history for {product.title}\n"
        f"Latest Price: {format_price(product.current_price, product.currency)}"
    )

    await context.bot.send_photo(
        chat_id=update.effective_chat.id,
        photo=io.BytesIO(chart_bytes),
        caption=caption,
    )
