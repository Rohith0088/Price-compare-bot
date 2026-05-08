from telegram import Update
from telegram.ext import ContextTypes
from bot.services.scrape_service import scrape_url
from bot.services.compare_service import compare_products
from bot.utils.exceptions import ScrapeError
from bot.utils.url import extract_urls, is_valid_url


async def compare_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return

    urls = extract_urls(update.message.text or "")
    if len(urls) < 2:
        await update.message.reply_text("Usage: /compare <url1> <url2>")
        return

    results = []
    for url in urls:
        if not is_valid_url(url):
            await update.message.reply_text(f"Invalid URL: {url}")
            continue
        try:
            product = await scrape_url(url)
        except ScrapeError as exc:
            await update.message.reply_text(f"Could not scrape {url}: {exc}")
            continue
        results.append(product)

    cheapest, sorted_items = compare_products(results)
    if not cheapest:
        await update.message.reply_text("No prices found to compare.")
        return

    lines = ["Price comparison (lowest first):"]
    for item in sorted_items:
        lines.append(f"- {item.site}: {item.currency} {item.price:,.2f}")
    lines.append(f"Cheapest: {cheapest.site}")
    await update.message.reply_text("\n".join(lines))
