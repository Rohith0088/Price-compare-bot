from telegram import Bot
from telegram.error import TelegramError
from bot.utils.logging import get_logger
from bot.utils.price import format_price
from bot.utils.text import format_product_message


logger = get_logger(__name__)


class Notifier:
    def __init__(self, bot: Bot) -> None:
        self.bot = bot

    async def send_price_drop_alert(
        self,
        chat_id: int,
        product: object,
        previous_price: float,
        current_price: float,
    ) -> None:
        message = (
            "Price Dropped!\n"
            f"Product: {product.title}\n"
            f"Previous Price: {format_price(previous_price, product.currency)}\n"
            f"Current Price: {format_price(current_price, product.currency)}\n"
            f"Buy Now: {product.url}"
        )

        try:
            if product.image:
                await self.bot.send_photo(chat_id=chat_id, photo=product.image, caption=message)
            else:
                await self.bot.send_message(chat_id=chat_id, text=message)
        except TelegramError as exc:
            logger.warning("Failed to send alert: %s", exc)

    async def send_product_card(self, chat_id: int, product: object) -> None:
        message = format_product_message(product)
        try:
            if product.image:
                await self.bot.send_photo(chat_id=chat_id, photo=product.image, caption=message)
            else:
                await self.bot.send_message(chat_id=chat_id, text=message)
        except TelegramError as exc:
            logger.warning("Failed to send product card: %s", exc)
