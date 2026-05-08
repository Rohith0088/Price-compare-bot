import os
from dataclasses import dataclass
from dotenv import load_dotenv


load_dotenv()


def _get_env(name: str, default: str = "") -> str:
    return os.getenv(name, default)


def _get_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _get_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    try:
        return int(value)
    except ValueError:
        return default


def _normalize_webhook_path(path: str) -> str:
    if not path:
        return "/webhook"
    if not path.startswith("/"):
        return f"/{path}"
    return path


@dataclass(frozen=True)
class Settings:
    bot_token: str
    webhook_url: str
    webhook_path: str
    webhook_secret: str
    database_url: str
    user_agent: str
    price_check_interval_minutes: int
    enable_selenium: bool
    selenium_driver_path: str
    log_level: str
    timezone: str

    @property
    def webhook_full_url(self) -> str:
        base = self.webhook_url.rstrip("/")
        return f"{base}{self.webhook_path}"


settings = Settings(
    bot_token=_get_env("BOT_TOKEN"),
    webhook_url=_get_env("WEBHOOK_URL"),
    webhook_path=_normalize_webhook_path(_get_env("WEBHOOK_PATH", "/webhook")),
    webhook_secret=_get_env("WEBHOOK_SECRET"),
    database_url=_get_env("DATABASE_URL", "sqlite+aiosqlite:///./price_tracker.db"),
    user_agent=_get_env(
        "USER_AGENT",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/123.0 Safari/537.36",
    ),
    price_check_interval_minutes=_get_int("PRICE_CHECK_INTERVAL_MINUTES", 30),
    enable_selenium=_get_bool("ENABLE_SELENIUM", False),
    selenium_driver_path=_get_env("SELENIUM_DRIVER_PATH"),
    log_level=_get_env("LOG_LEVEL", "INFO"),
    timezone=_get_env("TIMEZONE", "UTC"),
)
