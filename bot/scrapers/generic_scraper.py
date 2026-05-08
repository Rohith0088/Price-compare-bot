import requests
from bs4 import BeautifulSoup
from bot.utils.config import settings
from bot.utils.exceptions import ScrapeError
from bot.utils.price import parse_price, detect_currency
from bot.scrapers.base import ScraperResult


def _fetch_html(url: str) -> str:
    headers = {"User-Agent": settings.user_agent, "Accept-Language": "en-US,en;q=0.9"}
    response = requests.get(url, headers=headers, timeout=20)
    if response.status_code >= 400:
        raise ScrapeError(f"HTTP {response.status_code} while fetching the page")
    return response.text


def parse_generic_from_soup(soup: BeautifulSoup, url: str, site: str) -> ScraperResult:
    title = None
    title_tag = soup.select_one('meta[property="og:title"]')
    if title_tag and title_tag.get("content"):
        title = title_tag.get("content")
    if not title:
        title_element = soup.select_one("title")
        title = title_element.get_text(strip=True) if title_element else None

    price_text = None
    price_meta = soup.select_one('meta[property="product:price:amount"]')
    if price_meta and price_meta.get("content"):
        price_text = price_meta.get("content")
    if not price_text:
        price_item = soup.select_one('[itemprop="price"]')
        if price_item:
            price_text = price_item.get("content") or price_item.get_text(strip=True)

    currency = None
    currency_meta = soup.select_one('meta[property="product:price:currency"]')
    if currency_meta and currency_meta.get("content"):
        currency = currency_meta.get("content")
    if not currency:
        currency_item = soup.select_one('[itemprop="priceCurrency"]')
        if currency_item:
            currency = currency_item.get("content") or currency_item.get_text(strip=True)

    image = None
    image_meta = soup.select_one('meta[property="og:image"]')
    if image_meta and image_meta.get("content"):
        image = image_meta.get("content")
    if not image:
        image_item = soup.select_one('[itemprop="image"]')
        if image_item:
            image = image_item.get("content") or image_item.get("src")

    availability = "Unknown"
    availability_meta = soup.select_one('[itemprop="availability"]')
    if availability_meta:
        availability = availability_meta.get("content") or availability_meta.get_text(strip=True)

    price = parse_price(price_text)
    currency = currency or detect_currency(price_text, default="INR")

    if not title or price is None:
        raise ScrapeError("Could not extract title or price from this page")

    return ScraperResult(
        title=title,
        price=price,
        currency=currency,
        image=image,
        availability=availability,
        discount=None,
        url=url,
        site=site,
    )


def scrape(url: str, site: str = "generic") -> ScraperResult:
    html = _fetch_html(url)
    soup = BeautifulSoup(html, "html.parser")
    return parse_generic_from_soup(soup, url, site)
