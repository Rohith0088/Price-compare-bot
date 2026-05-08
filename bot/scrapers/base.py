from dataclasses import dataclass
from typing import Optional


@dataclass
class ScraperResult:
    title: str
    price: Optional[float]
    currency: str
    image: Optional[str]
    availability: str
    discount: Optional[str]
    url: str
    site: str


class BaseScraper:
    def scrape(self, url: str) -> ScraperResult:
        raise NotImplementedError
