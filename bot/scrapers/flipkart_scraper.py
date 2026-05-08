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
    return response.text


def scrape(url: str) -> ScraperResult:
    html = _fetch_html(url)
    soup = BeautifulSoup(html, "html.parser")

    title_element = soup.select_one("span.B_NuCI") or soup.select_one("h1 span")
    title = title_element.get_text(strip=True) if title_element else None

    price_element = soup.select_one("div._30jeq3") or soup.select_one("div._16Jk6d")
    price_text = price_element.get_text(strip=True) if price_element else None

    price = parse_price(price_text)
    currency = detect_currency(price_text, default="INR")

    discount_element = soup.select_one("div._3Ay6Sb")
    discount = discount_element.get_text(strip=True) if discount_element else None

    image_element = soup.select_one("img._396cs4") or soup.select_one("img._2r_T1I")
    image = image_element.get("src") if image_element else None

    availability = "In Stock"
    if "out of stock" in html.lower():
        availability = "Out of Stock"

    if not title or price is None:
        return parse_generic_from_soup(soup, url, "flipkart")

    return ScraperResult(
        title=title,
        price=price,
        currency=currency,
        image=image,
        availability=availability,
        discount=discount,
        url=url,
        site="flipkart",
    )
