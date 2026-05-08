from bs4 import BeautifulSoup
from bot.utils.config import settings
from bot.utils.exceptions import ScrapeError
from bot.scrapers.generic_scraper import parse_generic_from_soup


def scrape(url: str, site: str) -> object:
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.chrome.service import Service
    except Exception as exc:
        raise ScrapeError("Selenium is not available in this environment") from exc

    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument(f"user-agent={settings.user_agent}")

    service = Service(settings.selenium_driver_path) if settings.selenium_driver_path else None

    try:
        if service:
            driver = webdriver.Chrome(service=service, options=options)
        else:
            driver = webdriver.Chrome(options=options)
    except Exception as exc:
        raise ScrapeError("Could not start the Selenium driver") from exc

    try:
        driver.get(url)
        html = driver.page_source
    finally:
        driver.quit()

    soup = BeautifulSoup(html, "html.parser")
    return parse_generic_from_soup(soup, url, site)
