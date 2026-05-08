from telegram import Update
from telegram.ext import ContextTypes
from bot.utils.logging import get_logger


logger = get_logger(__name__)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.exception("Unhandled error", exc_info=context.error)

    if isinstance(update, Update) and update.effective_chat:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text="Something went wrong. Please try again in a minute.",
        )
