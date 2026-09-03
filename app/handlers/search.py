from math import ceil
from typing import List

from aiogram import Router
from aiogram.types import CallbackQuery, Message

from app.database.db import async_session_factory
from app.database.models import Specialist
from app.keyboards.callbacks import SpecialistSearchPageCallback
from app.keyboards.inline import (
    search_pagination_keyboard,
    specialist_profile_keyboard,
)
from app.keyboards.reply import main_menu_keyboard
from app.services.matching_service import (
    find_specialists,
    get_rating_stats_bulk,
    record_profile_view,
)

router = Router()
PAGE_SIZE = 5


def format_specialist(s: Specialist, rating_stats=None) -> str:
    if rating_stats:
        avg, count = rating_stats
        rating_line = f"⭐ {avg} ({count} ta baho)"
    else:
        rating_line = "⭐ Hali baholanmagan"
    return (
        f"👤 Ism: <b>{s.full_name}</b>\n"
        f"🛠 Kasb: {s.profession}\n"
        f"📍 Viloyat: {s.region}\n"
        f"📍 Tuman: {s.district}\n"
        f"📞 Telefon: {s.phone_number}\n"
        f"{rating_line}"
    )


async def _send_search_page(
    message: Message,
    profession: str,
    region: str,
    district: str,
    page: int,
) -> None:
    async with async_session_factory() as session:
        specialists: List[Specialist] = await find_specialists(
            session=session,
            profession=profession,
            region=region,
            district=district,
        )
        rating_stats = await get_rating_stats_bulk(session, [s.id for s in specialists])

    if not specialists:
        await message.answer(
            f"😔 <b>{profession}</b> bo'yicha <b>{district}</b>, <b>{region}</b>da "
            "hozircha mutaxassis topilmadi.\n\nKeyinroq qayta urinib ko'ring.",
            reply_markup=main_menu_keyboard(),
            parse_mode="HTML",
        )
        return

    total = len(specialists)
    pages = ceil(total / PAGE_SIZE)
    page = max(1, min(page, pages))
    start = (page - 1) * PAGE_SIZE
    end = start + PAGE_SIZE
    current_items = specialists[start:end]
    has_next = page < pages

    header = (
        f"✅ <b>{profession}</b> — {district}, {region}\n"
        f"Topildi: <b>{total} mutaxassis</b>\n"
        f"Sahifa: <b>{page}/{pages}</b>\n\n"
        "────────────────────"
    )
    await message.answer(header, parse_mode="HTML")

    async with async_session_factory() as session:
        for specialist in current_items:
            await message.answer(
                format_specialist(specialist, rating_stats.get(specialist.id)),
                parse_mode="HTML",
                reply_markup=specialist_profile_keyboard(specialist.id),
            )
            await record_profile_view(session, specialist.id, message.from_user.id)

    await message.answer(
        "Sahifalar orasida yurish uchun tugmalardan foydalaning.",
        reply_markup=search_pagination_keyboard(
            profession=profession,
            region=region,
            district=district,
            page=page,
            has_next=has_next,
        ),
    )
    await message.answer(
        "Bosh menyuga qaytish uchun tugmani bosing.",
        reply_markup=main_menu_keyboard(),
    )


async def perform_search(
    message: Message,
    profession: str,
    region: str,
    district: str,
) -> None:
    await _send_search_page(message, profession, region, district, page=1)


@router.callback_query(SpecialistSearchPageCallback.filter())
async def paginate_search(query: CallbackQuery, callback_data: SpecialistSearchPageCallback) -> None:
    await query.answer()
    await _send_search_page(
        query.message,
        callback_data.profession,
        callback_data.region,
        callback_data.district,
        callback_data.page,
    )
