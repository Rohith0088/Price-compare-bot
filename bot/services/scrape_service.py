import asyncio
from bot.scrapers.amazon_scraper import scrape as amazon_scrape
from bot.scrapers.flipkart_scraper import scrape as flipkart_scrape
from bot.scrapers.generic_scraper import scrape as generic_scrape
from bot.scrapers.selenium_fallback import scrape as selenium_scrape
from bot.utils.config import settings
from bot.utils.exceptions import ScrapeError
from bot.utils.logging import get_logger
from bot.utils.url import get_site_key


logger = get_logger(__name__)


def _scrape_url_sync(url: str) -> object:
    site = get_site_key(url)
    try:
        if site == "amazon":
            return amazon_scrape(url)
        if site == "flipkart":
            return flipkart_scrape(url)
        return generic_scrape(url, site)
    except ScrapeError as exc:
        if settings.enable_selenium:
            logger.warning("Primary scraping failed, trying Selenium: %s", exc)
            return selenium_scrape(url, site)
        raise


async def scrape_url(url: str) -> object:
    return await asyncio.to_thread(_scrape_url_sync, url)
