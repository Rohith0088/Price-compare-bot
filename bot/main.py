from fastapi import FastAPI, Header, HTTPException, Request
from telegram import Update
from telegram.ext import Application
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from bot.database.init_db import init_db
from bot.handlers import add_handlers
from bot.services.price_check_service import PriceCheckService
from bot.utils.config import settings
from bot.utils.logging import configure_logging, get_logger


logger = get_logger(__name__)

app = FastAPI(title="Price Tracker Bot", version="1.0.0")

application = Application.builder().token(settings.bot_token).build()
add_handlers(application)


async def _setup_webhook() -> None:
    await application.bot.set_webhook(
        url=settings.webhook_full_url,
        secret_token=settings.webhook_secret or None,
        drop_pending_updates=True,
    )


@app.on_event("startup")
async def on_startup() -> None:
    configure_logging()

    if not settings.bot_token:
        raise RuntimeError("BOT_TOKEN is not set")
    if not settings.webhook_url:
        raise RuntimeError("WEBHOOK_URL is not set")

    await init_db()
    await application.initialize()
    await application.start()
    await _setup_webhook()

    scheduler = AsyncIOScheduler(timezone=settings.timezone)
    price_checker = PriceCheckService(application.bot)
    scheduler.add_job(
        price_checker.run_price_check,
        "interval",
        minutes=settings.price_check_interval_minutes,
        max_instances=1,
        coalesce=True,
    )
    scheduler.start()

    app.state.scheduler = scheduler
    app.state.price_checker = price_checker

    logger.info("Startup complete")


@app.on_event("shutdown")
async def on_shutdown() -> None:
    scheduler = getattr(app.state, "scheduler", None)
    if scheduler:
        scheduler.shutdown(wait=False)

    try:
        await application.bot.delete_webhook(drop_pending_updates=True)
    except Exception:
        logger.exception("Failed to delete webhook")

    await application.stop()
    await application.shutdown()


@app.post(settings.webhook_path)
async def telegram_webhook(
    request: Request,
    x_telegram_bot_api_secret_token: str | None = Header(default=None),
) -> dict:
    if settings.webhook_secret and x_telegram_bot_api_secret_token != settings.webhook_secret:
        raise HTTPException(status_code=401, detail="Invalid secret token")

    payload = await request.json()
    update = Update.de_json(payload, application.bot)
    await application.process_update(update)
    return {"ok": True}


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
