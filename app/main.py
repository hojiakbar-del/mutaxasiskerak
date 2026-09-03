import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from app.config.settings import BOT_TOKEN
from app.database.db import init_db
from app.handlers import start, specialist, customer, rating, dashboard

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


async def main() -> None:
    logger.info("Initialising database...")
    await init_db()

    bot = Bot(
        token=BOT_TOKEN,    
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())

    # Register routers in order — more specific before general
    dp.include_router(start.router)
    dp.include_router(rating.router)
    dp.include_router(dashboard.router)
    dp.include_router(specialist.router)
    dp.include_router(customer.router)

    logger.info("Text link establishing...")
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())


if __name__ == "__main__":
    asyncio.run(main())
