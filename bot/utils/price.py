import re
from typing import Optional


def parse_price(text: Optional[str]) -> Optional[float]:
    if not text:
        return None
    cleaned = text.replace(",", "")
    cleaned = re.sub(r"[^0-9.]+", "", cleaned)
    if not cleaned:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def detect_currency(text: Optional[str], default: str = "INR") -> str:
    if not text:
        return default
    if "USD" in text or "$" in text:
        return "USD"
    if "INR" in text or "Rs" in text or "Rupee" in text:
        return "INR"
    if "GBP" in text or "Pound" in text:
        return "GBP"
    if "AED" in text:
        return "AED"
    return default


def parse_discount(text: Optional[str]) -> Optional[float]:
    if not text:
        return None
    match = re.search(r"(\d+(?:\.\d+)?)", text)
    if not match:
        return None
    return float(match.group(1))


def format_price(price: Optional[float], currency: str = "INR") -> str:
    if price is None:
        return "N/A"
    return f"{currency} {price:,.2f}"


def format_discount(discount: Optional[float] | str) -> str:
    if discount is None:
        return "N/A"
    if isinstance(discount, str):
        return discount
    return f"{discount:.0f}%"
