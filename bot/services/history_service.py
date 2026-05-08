import asyncio
import io
from typing import List, Tuple, Optional
from sqlalchemy import select
from bot.database.session import session_scope
from bot.models.tracked_product import TrackedProduct
from bot.models.price_history import PriceHistory
from bot.utils.logging import get_logger


logger = get_logger(__name__)


def _build_chart_sync(title: str, history: List[PriceHistory]) -> bytes:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    dates = [item.checked_at for item in history]
    prices = [item.price for item in history]

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(dates, prices, marker="o", linewidth=2)
    ax.set_title(title)
    ax.set_xlabel("Date")
    ax.set_ylabel("Price")
    ax.grid(True, linestyle="--", alpha=0.5)
    fig.autofmt_xdate()

    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", bbox_inches="tight")
    plt.close(fig)
    buffer.seek(0)
    return buffer.read()


async def get_history(user_id: int, product_id: int) -> Tuple[Optional[TrackedProduct], List[PriceHistory]]:
    async with session_scope() as session:
        product = await session.get(TrackedProduct, product_id)
        if not product or product.user_id != user_id or not product.active:
            return None, []

        result = await session.execute(
            select(PriceHistory)
            .where(PriceHistory.tracked_product_id == product_id)
            .order_by(PriceHistory.checked_at.asc())
        )
        history = list(result.scalars().all())
        return product, history


async def build_price_chart(title: str, history: List[PriceHistory]) -> bytes:
    return await asyncio.to_thread(_build_chart_sync, title, history)
