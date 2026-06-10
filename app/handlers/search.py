from aiogram.types import Message

from app.database.db import async_session_factory
from app.database.models import Specialist
from app.keyboards.reply import main_menu_keyboard
from app.services.matching_service import find_specialists
from typing import List


def format_specialist(s: Specialist) -> str:
    return (
        f"👤 Ism: <b>{s.full_name}</b>\n"
        f"🛠 Kasb: {s.profession}\n"
        f"📍 Viloyat: {s.region}\n"
        f"📍 Tuman: {s.district}\n"
        f"📞 Telefon: {s.phone_number}"
    )


async def perform_search(
    message: Message,
    profession: str,
    region: str,
    district: str,
) -> None:
    async with async_session_factory() as session:
        specialists: List[Specialist] = await find_specialists(
            session=session,
            profession=profession,
            region=region,
            district=district,
        )

    if not specialists:
        await message.answer(
            f"😔 <b>{profession}</b> bo'yicha <b>{district}</b>, <b>{region}</b>da "
            "hozircha mutaxassis topilmadi.\n\n"
            "Keyinroq qayta urinib ko'ring.",
            reply_markup=main_menu_keyboard(),
            parse_mode="HTML",
        )
        return

    header = (
        f"✅ <b>{profession}</b> — {district}, {region}\n"
        f"Topildi: <b>{len(specialists)} mutaxassis</b>\n\n"
        "─────────────────────"
    )
    await message.answer(header, parse_mode="HTML")

    for specialist in specialists:
        await message.answer(
            format_specialist(specialist),
            parse_mode="HTML",
        )

    await message.answer(
        "Bosh menyuga qaytish uchun tugmani bosing.",
        reply_markup=main_menu_keyboard(),
    )
