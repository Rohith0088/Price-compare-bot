import re
from urllib.parse import urlparse
from typing import List


_URL_RE = re.compile(r"(https?://\S+)")


def extract_urls(text: str) -> List[str]:
    if not text:
        return []
    urls = []
    for match in _URL_RE.findall(text):
        url = match.strip().rstrip(").,>")
        urls.append(url)
    return urls


def is_valid_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
        return parsed.scheme in {"http", "https"} and bool(parsed.netloc)
    except ValueError:
        return False


def get_site_key(url: str) -> str:
    host = urlparse(url).netloc.lower()
    if "amazon." in host:
        return "amazon"
    if "flipkart." in host:
        return "flipkart"
    if "myntra." in host:
        return "myntra"
    if "ajio." in host:
        return "ajio"
    return "generic"
