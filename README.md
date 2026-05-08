# Telegram Ecommerce Price Tracker Bot

A beginner-friendly Telegram bot that tracks ecommerce product prices, stores history in SQLite, and sends price drop alerts. It uses FastAPI for the webhook, python-telegram-bot for Telegram integration, SQLAlchemy for the database, and APScheduler for periodic price checks.

This project is for educational and portfolio purposes.

## Features

- Track products from Amazon, Flipkart, and other ecommerce sites
- Extract title, price, discount, image, and availability
- Compare prices across multiple URLs
- Store users, tracked products, and price history in SQLite
- Send price drop alerts automatically
- Generate a price history chart as a PNG
- Optional Selenium fallback for hard-to-scrape pages

## Project Structure

```
price_tracker_bot/
├── bot/
│   ├── handlers/
│   ├── services/
│   ├── scrapers/
│   ├── database/
│   ├── models/
│   ├── utils/
│   └── main.py
├── docs/
│   └── EXPLANATIONS.md
├── .env.example
├── .gitignore
├── requirements.txt
└── run.py
```

## Step-by-Step Setup

### 1) Install Python 3.12+

- Download and install Python from https://www.python.org/downloads/
- On Windows, check the box "Add Python to PATH" during installation

Verify:

```
python --version
```

### 2) Create a virtual environment

From the project root:

```
python -m venv .venv
```

### 3) Activate the virtual environment

Windows (PowerShell):

```
.\.venv\Scripts\Activate.ps1
```

Windows (cmd):

```
.\.venv\Scripts\activate.bat
```

macOS/Linux:

```
source .venv/bin/activate
```

### 4) Install dependencies

```
pip install -r requirements.txt
```

### 5) Create a Telegram bot token

1. Open Telegram and chat with **@BotFather**
2. Run `/newbot`
3. Choose a name and username
4. Copy the token (looks like `123456:ABC...`)

### 6) Create a .env file

Copy the example and fill in your values:

```
copy .env.example .env
```

Edit `.env` and set:

- `BOT_TOKEN` - your Telegram bot token
- `WEBHOOK_URL` - your public HTTPS URL (see next step)
- `WEBHOOK_SECRET` - any random string

Example:

```
BOT_TOKEN=123456:ABCDEF
WEBHOOK_URL=https://your-public-domain.example
WEBHOOK_PATH=/webhook
WEBHOOK_SECRET=my-super-secret
```

### 7) Create a public HTTPS URL (local development)

Telegram requires an HTTPS webhook. For local development, use ngrok:

```
ngrok http 8000
```

Copy the HTTPS URL and put it in `WEBHOOK_URL`.

### 8) Run the bot

```
python run.py
```

Open your browser and check:

```
http://localhost:8000/health
```

You should see:

```
{"status":"ok"}
```

### 9) Test bot commands

Open Telegram and talk to your bot:

- `/start`
- `/help`
- `/track https://www.amazon.in/...`
- `/list`
- `/history 1`
- `/remove 1`

## Example Output

**User:**

```
/track https://amazon.in/some-product
```

**Bot:**

```
Product: iPhone 15
Site: amazon
Current Price: INR 72999.00
Discount: 10%
Availability: In Stock
Buy Now: https://amazon.in/some-product

Tracking started successfully.
```

## Price Drop Alerts

The scheduler checks prices every 30 minutes. When a price drops, the bot sends:

```
Price Dropped!
Product: Example Phone
Previous Price: INR 55000.00
Current Price: INR 51000.00
Buy Now: https://example.com/product
```

## Selenium Fallback (Optional)

Some sites block normal requests. You can enable Selenium:

1. Set `ENABLE_SELENIUM=true` in `.env`
2. Install Chrome or Edge
3. Download the matching WebDriver and put it in your PATH
4. Optionally set `SELENIUM_DRIVER_PATH` in `.env`

If Selenium fails, the bot falls back to the normal request-based scrapers.

## Database and ORM

- SQLite is used for local development
- SQLAlchemy ORM maps Python classes to database tables
- Tables are created automatically on startup

For real migrations, you can use Alembic later. For a beginner project, auto-create is enough.

## Deployment (Render)

1. Push the project to GitHub
2. Create a new Web Service on Render
3. Set the build command:

```
pip install -r requirements.txt
```

4. Set the start command:

```
python run.py
```

5. Add environment variables from your `.env`
6. Use the Render public URL as `WEBHOOK_URL`

**Important:** SQLite files are not persistent on Render free tiers. For production, use a managed database.

## Troubleshooting

- If the bot does not reply, verify the webhook URL and secret
- If scraping fails, try enabling Selenium or use a different product URL
- If the bot crashes, check `logs/bot.log`

## Documentation

For a beginner-friendly walkthrough of every file and function, read:

- docs/EXPLANATIONS.md
