from telegram import Update
from telegram.ext import ContextTypes
from bot.services.scrape_service import scrape_url
from bot.services.tracking_service import ensure_user, add_tracked_product
from bot.services.compare_service import compare_products
from bot.utils.exceptions import ScrapeError
from bot.utils.text import format_product_message
from bot.utils.url import extract_urls, is_valid_url


async def track_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.effective_user:
        return

    urls = extract_urls(update.message.text or "")
    if not urls:
        await update.message.reply_text("Usage: /track <url1> [url2 ...]")
        return

    user_id = await ensure_user(update.effective_user)
    scraped_items = []

    for url in urls:
        if not is_valid_url(url):
            await update.message.reply_text(f"Invalid URL: {url}")
            continue

        try:
            product = await scrape_url(url)
        except ScrapeError as exc:
            await update.message.reply_text(f"Could not scrape {url}: {exc}")
            continue

        await add_tracked_product(user_id, product)
        scraped_items.append(product)

        message = format_product_message(product) + "\n\nTracking started successfully."
        if product.image:
            await context.bot.send_photo(
                chat_id=update.effective_chat.id,
                photo=product.image,
                caption=message,
            )
        else:
            await update.message.reply_text(message)

    if len(scraped_items) >= 2:
        cheapest, sorted_items = compare_products(scraped_items)
        if cheapest:
            lines = ["Price comparison (lowest first):"]
            for item in sorted_items:
                lines.append(f"- {item.site}: {item.currency} {item.price:,.2f}")
            lines.append(f"Cheapest: {cheapest.site}")
            await update.message.reply_text("\n".join(lines))
