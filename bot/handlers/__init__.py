from telegram.ext import Application, CommandHandler
from bot.handlers.start import start_handler
from bot.handlers.help import help_handler
from bot.handlers.track import track_handler
from bot.handlers.list_products import list_handler
from bot.handlers.remove import remove_handler
from bot.handlers.history import history_handler
from bot.handlers.compare import compare_handler
from bot.handlers.errors import error_handler


def add_handlers(application: Application) -> None:
    application.add_handler(CommandHandler("start", start_handler))
    application.add_handler(CommandHandler("help", help_handler))
    application.add_handler(CommandHandler("track", track_handler))
    application.add_handler(CommandHandler("list", list_handler))
    application.add_handler(CommandHandler("remove", remove_handler))
    application.add_handler(CommandHandler("history", history_handler))
    application.add_handler(CommandHandler("compare", compare_handler))
    application.add_error_handler(error_handler)
