import json
import requests
from bs4 import BeautifulSoup
from bot.utils.config import settings
from bot.utils.exceptions import ScrapeError
from bot.utils.price import parse_price, detect_currency
from bot.scrapers.base import ScraperResult
from bot.scrapers.generic_scraper import parse_generic_from_soup


def _fetch_html(url: str) -> str:
    headers = {
        "User-Agent": settings.user_agent,
        "Accept-Language": "en-US,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml",
    }
    response = requests.get(url, headers=headers, timeout=20)
    if response.status_code >= 400:
        raise ScrapeError(f"HTTP {response.status_code} while fetching the page")
    html = response.text
    if "captcha" in html.lower():
        raise ScrapeError("Amazon blocked the request (captcha)")
    return html


def _extract_image(soup: BeautifulSoup) -> str | None:
    image_tag = soup.select_one("#landingImage") or soup.select_one("#imgTagWrapperId img")
    if not image_tag:
        return None
    dynamic_image = image_tag.get("data-a-dynamic-image")
    if dynamic_image:
        try:
            data = json.loads(dynamic_image)
            if data:
                return next(iter(data.keys()))
        except json.JSONDecodeError:
            pass
    return image_tag.get("src")


def scrape(url: str) -> ScraperResult:
    html = _fetch_html(url)
    soup = BeautifulSoup(html, "html.parser")

    title_element = soup.select_one("#productTitle")
    title = title_element.get_text(strip=True) if title_element else None

    price_text = None
    price_element = soup.select_one("span.a-offscreen")
    if price_element:
        price_text = price_element.get_text(strip=True)
    if not price_text:
        whole = soup.select_one("span.a-price-whole")
        fraction = soup.select_one("span.a-price-fraction")
        if whole:
            price_text = whole.get_text(strip=True)
            if fraction:
                price_text = f"{price_text}.{fraction.get_text(strip=True)}"

    price = parse_price(price_text)
    currency = detect_currency(price_text, default="INR")

    availability_element = soup.select_one("#availability span")
    availability = availability_element.get_text(strip=True) if availability_element else "Unknown"

    discount_element = soup.select_one("span.savingsPercentage")
    discount = discount_element.get_text(strip=True) if discount_element else None

    image = _extract_image(soup)

    if not title or price is None:
        return parse_generic_from_soup(soup, url, "amazon")

    return ScraperResult(
        title=title,
        price=price,
        currency=currency,
        image=image,
        availability=availability,
        discount=discount,
        url=url,
        site="amazon",
    )
