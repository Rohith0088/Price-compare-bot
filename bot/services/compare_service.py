from typing import Iterable, Tuple, List


def compare_products(results: Iterable[object]) -> Tuple[object | None, List[object]]:
    items = [item for item in results if getattr(item, "price", None) is not None]
    if not items:
        return None, []
    items.sort(key=lambda item: item.price)
    return items[0], items
