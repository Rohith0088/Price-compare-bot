# Beginner-Friendly Code Walkthrough

This file explains every folder, file, and important function in the project. Use it as a guide while reading the code.

## Top-Level Files

### run.py
- Starts the FastAPI server with Uvicorn.
- This is the easiest entry point for local development.

### requirements.txt
- Lists all Python packages needed for the project.

### .env.example
- Shows all required environment variables.
- You copy this to `.env` and fill in your values.

### README.md
- Full setup guide, command usage, and deployment steps.

### .gitignore
- Prevents secrets, logs, and database files from being committed.

## bot/ Package

### bot/main.py
- Creates the FastAPI app and the Telegram Application object.
- `on_startup()` initializes the database, starts the bot, and registers the webhook.
- `on_shutdown()` removes the webhook and stops background services.
- `telegram_webhook()` receives Telegram updates and passes them to the bot.
- `health()` is a simple endpoint used for checks.

### bot/handlers/
Each file contains a single Telegram command handler.

#### start.py
- `start_handler()` welcomes the user and creates the user record if needed.

#### help.py
- `help_handler()` lists all available commands.

#### track.py
- `track_handler()` extracts URLs, scrapes product data, stores tracking info, and replies with results.

#### list_products.py
- `list_handler()` returns all active tracked products for the user.

#### remove.py
- `remove_handler()` stops tracking a product by ID or URL.

#### history.py
- `history_handler()` builds a price chart and sends it as a PNG.

#### compare.py
- `compare_handler()` compares prices from multiple URLs without saving them.

#### errors.py
- `error_handler()` logs unexpected errors and notifies the user.

### bot/services/
This is the "business logic" layer.

#### scrape_service.py
- `_scrape_url_sync()` picks the correct scraper based on the site.
- `scrape_url()` runs scraping in a background thread to keep the event loop responsive.

#### tracking_service.py
- `ensure_user()` creates the user record if it does not exist.
- `add_tracked_product()` inserts or updates a tracked product and price history.
- `list_tracked_products()` returns the user's tracked products.
- `remove_tracked_product()` marks a tracked product inactive.
- `get_tracked_product()` fetches a single tracked product by ID.

#### compare_service.py
- `compare_products()` sorts products by price and returns the cheapest one.

#### history_service.py
- `get_history()` loads a product plus its price history.
- `build_price_chart()` renders the PNG using matplotlib.

#### notifier.py
- `Notifier.send_price_drop_alert()` sends a price drop message.
- `Notifier.send_product_card()` sends a product summary with optional image.

#### price_check_service.py
- `run_price_check()` loads all tracked products and checks for new prices.
- `_check_single()` updates the database and triggers notifications when price drops.

### bot/scrapers/
Each file extracts data from a product page.

#### base.py
- `ScraperResult` is the normalized result shape.
- `BaseScraper` is a simple interface example.

#### amazon_scraper.py
- `_fetch_html()` downloads the page with headers.
- `_extract_image()` pulls the main product image.
- `scrape()` returns title, price, discount, and availability.

#### flipkart_scraper.py
- `_fetch_html()` downloads the page with headers.
- `scrape()` extracts title, price, discount, and availability.

#### generic_scraper.py
- `_fetch_html()` downloads any product page.
- `parse_generic_from_soup()` extracts common metadata like og:title and price meta tags.
- `scrape()` wraps the fetch and parse steps.

#### selenium_fallback.py
- `scrape()` uses Selenium WebDriver to load JS-heavy pages, then parses HTML.

### bot/database/

#### session.py
- Creates the async SQLAlchemy engine and session factory.
- `session_scope()` wraps sessions with commit and rollback handling.

#### init_db.py
- `init_db()` creates all tables on startup.

### bot/models/

#### base.py
- Defines SQLAlchemy `Base` used by all models.

#### user.py
- `User` table with Telegram user data.

#### tracked_product.py
- `TrackedProduct` table for items users track.

#### price_history.py
- `PriceHistory` table for historical prices.

### bot/utils/

#### config.py
- Loads environment variables and exposes them via the `settings` object.

#### logging.py
- Creates console and file logging.

#### price.py
- `parse_price()` converts text to numbers.
- `detect_currency()` guesses the currency.
- `parse_discount()` extracts a percent.
- `format_price()` and `format_discount()` are for display.

#### url.py
- `extract_urls()` finds URLs in user messages.
- `is_valid_url()` validates URL structure.
- `get_site_key()` detects the ecommerce site.

#### text.py
- `format_product_message()` turns product data into a readable message.
- `format_list_item()` formats a product for the /list command.

#### exceptions.py
- Custom error types for clean error handling.
