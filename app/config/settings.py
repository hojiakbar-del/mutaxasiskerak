from dotenv import load_dotenv
import os

load_dotenv()

BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
DATABASE_URL: str = "sqlite+aiosqlite:///mutaxasis.db"

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN is not set in .env file")
