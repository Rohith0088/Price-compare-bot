from typing import Any, Optional
from bot.utils.price import format_price, format_discount


def _get_value(product: Any, key: str, default: Optional[str] = None) -> Optional[str]:
    if isinstance(product, dict):
        return product.get(key, default)
    return getattr(product, key, default)


def format_product_message(product: Any) -> str:
    title = _get_value(product, "title", "Unknown")
    price = _get_value(product, "price", _get_value(product, "current_price"))
    currency = _get_value(product, "currency", "INR")
    discount = _get_value(product, "discount", _get_value(product, "discount_percent"))
    availability = _get_value(product, "availability", "Unknown")
    url = _get_value(product, "url", "")
    site = _get_value(product, "site", "Unknown")

    lines = [
        f"Product: {title}",
        f"Site: {site}",
        f"Current Price: {format_price(price, currency)}",
        f"Discount: {format_discount(discount)}",
        f"Availability: {availability}",
    ]
    if url:
        lines.append(f"Buy Now: {url}")
    return "\n".join(lines)


def format_list_item(product: Any) -> str:
    title = _get_value(product, "title", "Unknown")
    price = _get_value(product, "current_price")
    currency = _get_value(product, "currency", "INR")
    site = _get_value(product, "site", "Unknown")
    product_id = _get_value(product, "id", "?")
    return f"ID {product_id} | {title} | {format_price(price, currency)} | {site}"
