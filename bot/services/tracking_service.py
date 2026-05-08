from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import select
from bot.database.session import session_scope
from bot.models.user import User
from bot.models.tracked_product import TrackedProduct
from bot.models.price_history import PriceHistory
from bot.utils.price import parse_discount
from bot.utils.logging import get_logger


logger = get_logger(__name__)


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


async def ensure_user(telegram_user: object) -> int:
    async with session_scope() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_user.id)
        )
        user = result.scalar_one_or_none()
        if not user:
            user = User(
                telegram_id=telegram_user.id,
                username=telegram_user.username,
                first_name=telegram_user.first_name,
                last_name=telegram_user.last_name,
            )
            session.add(user)
            await session.flush()
        return user.id


async def add_tracked_product(user_id: int, product: object) -> TrackedProduct:
    discount_percent = parse_discount(getattr(product, "discount", None))
    now = _now_utc()

    async with session_scope() as session:
        result = await session.execute(
            select(TrackedProduct).where(
                TrackedProduct.user_id == user_id,
                TrackedProduct.url == product.url,
            )
        )
        tracked = result.scalar_one_or_none()

        if tracked is None:
            tracked = TrackedProduct(
                user_id=user_id,
                url=product.url,
                site=product.site,
                title=product.title,
                current_price=product.price,
                currency=product.currency,
                image=product.image,
                availability=product.availability,
                discount_percent=discount_percent,
                active=True,
                last_checked_at=now,
            )
            session.add(tracked)
            await session.flush()
        else:
            tracked.title = product.title
            tracked.current_price = product.price
            tracked.currency = product.currency
            tracked.image = product.image
            tracked.availability = product.availability
            tracked.discount_percent = discount_percent
            tracked.active = True
            tracked.last_checked_at = now

        if product.price is not None:
            history = PriceHistory(
                tracked_product_id=tracked.id,
                price=product.price,
                currency=product.currency,
                checked_at=now,
            )
            session.add(history)

        return tracked


async def list_tracked_products(user_id: int) -> list[TrackedProduct]:
    async with session_scope() as session:
        result = await session.execute(
            select(TrackedProduct)
            .where(
                TrackedProduct.user_id == user_id,
                TrackedProduct.active.is_(True),
            )
            .order_by(TrackedProduct.created_at.desc())
        )
        return list(result.scalars().all())


async def remove_tracked_product(user_id: int, identifier: str) -> Optional[TrackedProduct]:
    async with session_scope() as session:
        query = select(TrackedProduct).where(TrackedProduct.user_id == user_id)
        if identifier.isdigit():
            query = query.where(TrackedProduct.id == int(identifier))
        else:
            query = query.where(TrackedProduct.url == identifier)

        result = await session.execute(query)
        tracked = result.scalar_one_or_none()
        if not tracked:
            return None

        tracked.active = False
        tracked.last_checked_at = _now_utc()
        return tracked


async def get_tracked_product(user_id: int, product_id: int) -> Optional[TrackedProduct]:
    async with session_scope() as session:
        result = await session.execute(
            select(TrackedProduct).where(
                TrackedProduct.id == product_id,
                TrackedProduct.user_id == user_id,
                TrackedProduct.active.is_(True),
            )
        )
        return result.scalar_one_or_none()
