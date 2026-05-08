from datetime import datetime, timezone
from typing import List
from sqlalchemy import select
from bot.database.session import session_scope
from bot.models.tracked_product import TrackedProduct
from bot.models.price_history import PriceHistory
from bot.models.user import User
from bot.services.scrape_service import scrape_url
from bot.services.notifier import Notifier
from bot.utils.exceptions import ScrapeError
from bot.utils.logging import get_logger
from bot.utils.price import parse_discount


logger = get_logger(__name__)


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


class PriceCheckService:
    def __init__(self, bot: object) -> None:
        self.notifier = Notifier(bot)

    async def run_price_check(self) -> None:
        async with session_scope() as session:
            result = await session.execute(
                select(
                    TrackedProduct.id,
                    TrackedProduct.url,
                    TrackedProduct.current_price,
                    User.telegram_id,
                )
                .join(User)
                .where(TrackedProduct.active.is_(True))
            )
            tracked_rows = list(result.all())

        for product_id, url, previous_price, telegram_id in tracked_rows:
            await self._check_single(product_id, url, previous_price, telegram_id)

    async def _check_single(
        self,
        product_id: int,
        url: str,
        previous_price: float | None,
        telegram_id: int,
    ) -> None:
        try:
            scraped = await scrape_url(url)
        except ScrapeError as exc:
            logger.warning("Price check failed for %s: %s", url, exc)
            return

        if scraped.price is None:
            return

        now = _now_utc()
        discount_percent = parse_discount(getattr(scraped, "discount", None))

        async with session_scope() as session:
            product = await session.get(TrackedProduct, product_id)
            if not product or not product.active:
                return

            product.title = scraped.title
            product.current_price = scraped.price
            product.currency = scraped.currency
            product.image = scraped.image
            product.availability = scraped.availability
            product.discount_percent = discount_percent
            product.last_checked_at = now

            session.add(
                PriceHistory(
                    tracked_product_id=product.id,
                    price=scraped.price,
                    currency=scraped.currency,
                    checked_at=now,
                )
            )

        if previous_price is not None and scraped.price < previous_price:
            await self.notifier.send_price_drop_alert(
                chat_id=telegram_id,
                product=scraped,
                previous_price=previous_price,
                current_price=scraped.price,
            )
