from datetime import datetime, timedelta, timezone

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.database.db import async_session_factory
from app.keyboards.reply import main_menu_keyboard
from app.services.matching_service import (
    get_current_rating,
    get_latest_snapshot,
    get_specialist_by_telegram_id,
    get_weekly_view_count,
    save_snapshot,
)

router = Router()
TASHKENT = timezone(timedelta(hours=5))


@router.message(F.text == "📊 Dashboard")
async def dashboard(message: Message, state: FSMContext) -> None:
    await state.clear()
    async with async_session_factory() as session:
        specialist = await get_specialist_by_telegram_id(session, message.from_user.id)
        if specialist is None:
            await message.answer(
                "Dashboard faqat ro'yxatdan o'tgan mutaxassislar uchun.",
                reply_markup=main_menu_keyboard(),
            )
            return

        now = datetime.now(TASHKENT)
        since = now - timedelta(days=7)
        views = await get_weekly_view_count(session, specialist.id, since)
        avg_rating, review_count = await get_current_rating(session, specialist.id)
        prev = await get_latest_snapshot(session, specialist.id)
        prev_avg = prev.avg_rating if prev else None
        await save_snapshot(session, specialist.id, now, avg_rating, review_count)

    if avg_rating is None:
        rating_line = "Hali baho yo'q."
    elif prev_avg and prev_avg > 0:
        delta = round(((avg_rating - prev_avg) / prev_avg) * 100, 1)
        rating_line = f"Reyting: ⭐ {avg_rating} ({delta}% o'zgarish)"
    else:
        rating_line = f"Reyting: ⭐ {avg_rating}"

    await message.answer(
        f"📊 <b>Dashboard</b>\n\n"
        f"👤 {specialist.full_name}\n"
        f"🛠 {specialist.profession}\n"
        f"📍 {specialist.region}, {specialist.district}\n"
        f"👀 Bu hafta ko'rilganlar: {views}\n"
        f"{rating_line}\n"
        f"🗨 Baholar soni: {review_count}",
        parse_mode="HTML",
        reply_markup=main_menu_keyboard(),
    )
