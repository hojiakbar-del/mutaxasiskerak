# Mutaxasis Kerak 🛠

Telegram bot for finding local specialists and service providers in Uzbekistan.

## Features

- Two roles: **Customer** (searcher) and **Specialist** (service provider)
- Category + region + district based search
- Guided registration with FSM (step-by-step)
- Duplicate registration prevention
- All UI in Uzbek (Latin)

## Project Structure

```
app/
├── main.py                   # Entry point
├── config/
│   └── settings.py           # Env vars
├── database/
│   ├── db.py                 # Async engine & session
│   └── models.py             # SQLAlchemy ORM models
├── handlers/
│   ├── start.py              # /start command
│   ├── specialist.py         # Specialist registration flow
│   ├── customer.py           # Customer search flow
│   └── search.py             # Display search results
├── keyboards/
│   ├── reply.py              # Reply keyboards
│   └── inline.py             # Inline keyboards
├── states/
│   └── registration_states.py  # FSM state groups
├── services/
│   └── matching_service.py   # DB query logic
├── utils/
│   └── validators.py         # Phone & name validation
└── data/
    ├── categories.py         # Professions by category
    └── regions.py            # Uzbekistan regions & districts
```

## Requirements

- Python 3.12+
- A Telegram bot token from [@BotFather](https://t.me/BotFather)

## Installation

```bash
git clone <repo-url>
cd mutaxasis_kerak

python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the project root:

```
BOT_TOKEN=your_token_here
```

## Running

```bash
python app/main.py
```

The SQLite database (`mutaxasis.db`) is created automatically on first run.

## How It Works

### Customer Flow
1. Press **🔍 Mutaxassis qidiryapman**
2. Select a category (e.g. Uy ishlari)
3. Select a profession (e.g. Elektrik)
4. Select a region
5. Select a district
6. Receive a list of matching specialists

### Specialist Registration Flow
1. Press **🛠 Men xizmat ko'rsataman**
2. Enter full name
3. Select category and profession
4. Select region and district
5. Share phone number (via button or typed)
6. Registration complete ✅

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Bot framework | aiogram 3.x |
| Database | SQLite + aiosqlite |
| ORM | SQLAlchemy 2.0 (async) |
| State management | aiogram FSM (MemoryStorage) |
| Config | python-dotenv |
| Python | 3.12+ |
