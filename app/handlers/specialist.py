from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, Contact

from app.data.categories import CATEGORIES
from app.data.regions import REGIONS, ALL_REGIONS
from app.database.db import async_session_factory
from app.keyboards.reply import (
    cancel_keyboard,
    contact_keyboard,
    items_keyboard,
    main_menu_keyboard,
    REMOVE_KEYBOARD,
)
from app.services.matching_service import create_specialist, specialist_exists
from app.states.registration_states import SpecialistRegistration
from app.utils.validators import is_valid_full_name, is_valid_phone, normalize_phone

router = Router()

CATEGORY_NAMES = list(CATEGORIES.keys())


@router.message(F.text == "🛠 Men xizmat ko'rsataman")
async def start_specialist_registration(message: Message, state: FSMContext) -> None:
    async with async_session_factory() as session:
        already_registered = await specialist_exists(session, message.from_user.id)

    if already_registered:
        await message.answer(
            "✅ Siz allaqachon ro'yxatdan o'tgansiz.\n"
            "Qayta ro'yxatdan o'tish mumkin emas.",
            reply_markup=main_menu_keyboard(),
        )
        return

    await state.set_state(SpecialistRegistration.full_name)
    await message.answer(
        "Ismingiz va familiyangizni kiriting:\n"
        "<i>Misol: Akmal Toshmatov</i>",
        reply_markup=cancel_keyboard(),
        parse_mode="HTML",
    )


@router.message(SpecialistRegistration.full_name)
async def process_full_name(message: Message, state: FSMContext) -> None:
    if message.text == "❌ Bekor qilish":
        await _cancel(message, state)
        return

    name = (message.text or "").strip()
    if not is_valid_full_name(name):
        await message.answer(
            "❗ Iltimos, to'liq ism va familiyangizni kiriting (kamida 2 so'z)."
        )
        return

    await state.update_data(full_name=name)
    await state.set_state(SpecialistRegistration.category)
    await message.answer(
        "Kasb turini tanlang:",
        reply_markup=items_keyboard(CATEGORY_NAMES),
    )


@router.message(SpecialistRegistration.category)
async def process_category(message: Message, state: FSMContext) -> None:
    if message.text == "🔙 Orqaga":
        await state.set_state(SpecialistRegistration.full_name)
        await message.answer(
            "Ismingiz va familiyangizni kiriting:",
            reply_markup=cancel_keyboard(),
        )
        return
    if message.text == "❌ Bekor qilish":
        await _cancel(message, state)
        return

    chosen = message.text
    if chosen not in CATEGORIES:
        await message.answer("❗ Iltimos, ro'yxatdan kasb turini tanlang.")
        return

    professions = CATEGORIES[chosen]
    await state.update_data(category=chosen)
    await state.set_state(SpecialistRegistration.profession)
    await message.answer(
        "Kasb(mutaxassislik)ingizni tanlang:",
        reply_markup=items_keyboard(professions),
    )


@router.message(SpecialistRegistration.profession)
async def process_profession(message: Message, state: FSMContext) -> None:
    if message.text == "🔙 Orqaga":
        await state.set_state(SpecialistRegistration.category)
        await message.answer(
            "Kasb turini tanlang:",
            reply_markup=items_keyboard(CATEGORY_NAMES),
        )
        return
    if message.text == "❌ Bekor qilish":
        await _cancel(message, state)
        return

    data = await state.get_data()
    category = data.get("category", "")
    allowed = CATEGORIES.get(category, [])
    if message.text not in allowed:
        await message.answer("❗ Iltimos, ro'yxatdan kasb tanlang.")
        return

    await state.update_data(profession=message.text)
    await state.set_state(SpecialistRegistration.region)
    await message.answer(
        "Viloyatingizni tanlang:",
        reply_markup=items_keyboard(ALL_REGIONS),
    )


@router.message(SpecialistRegistration.region)
async def process_region(message: Message, state: FSMContext) -> None:
    if message.text == "🔙 Orqaga":
        data = await state.get_data()
        category = data.get("category", "")
        professions = CATEGORIES.get(category, [])
        await state.set_state(SpecialistRegistration.profession)
        await message.answer(
            "Kasb(mutaxassislik)ingizni tanlang:",
            reply_markup=items_keyboard(professions),
        )
        return
    if message.text == "❌ Bekor qilish":
        await _cancel(message, state)
        return

    if message.text not in REGIONS:
        await message.answer("❗ Iltimos, ro'yxatdan viloyat tanlang.")
        return

    await state.update_data(region=message.text)
    districts = REGIONS[message.text]
    await state.set_state(SpecialistRegistration.district)
    await message.answer(
        "Tumaningizni tanlang:",
        reply_markup=items_keyboard(districts),
    )


@router.message(SpecialistRegistration.district)
async def process_district(message: Message, state: FSMContext) -> None:
    if message.text == "🔙 Orqaga":
        await state.set_state(SpecialistRegistration.region)
        await message.answer(
            "Viloyatingizni tanlang:",
            reply_markup=items_keyboard(ALL_REGIONS),
        )
        return
    if message.text == "❌ Bekor qilish":
        await _cancel(message, state)
        return

    data = await state.get_data()
    region = data.get("region", "")
    districts = REGIONS.get(region, [])
    if message.text not in districts:
        await message.answer("❗ Iltimos, ro'yxatdan tuman tanlang.")
        return

    await state.update_data(district=message.text)
    await state.set_state(SpecialistRegistration.phone_number)
    await message.answer(
        "Telefon raqamingizni ulashing yoki qo'lda kiriting:\n"
        "<i>Misol: +998901234567</i>",
        reply_markup=contact_keyboard(),
        parse_mode="HTML",
    )


@router.message(SpecialistRegistration.phone_number, F.contact)
async def process_phone_contact(message: Message, state: FSMContext) -> None:
    contact: Contact = message.contact
    phone = normalize_phone(contact.phone_number)
    if not phone.startswith("+"):
        phone = "+" + phone
    await _save_specialist(message, state, phone)


@router.message(SpecialistRegistration.phone_number, F.text)
async def process_phone_text(message: Message, state: FSMContext) -> None:
    if message.text == "🔙 Orqaga":
        data = await state.get_data()
        region = data.get("region", "")
        districts = REGIONS.get(region, [])
        await state.set_state(SpecialistRegistration.district)
        await message.answer(
            "Tumaningizni tanlang:",
            reply_markup=items_keyboard(districts),
        )
        return
    if message.text == "❌ Bekor qilish":
        await _cancel(message, state)
        return

    phone = normalize_phone(message.text or "")
    if not is_valid_phone(phone):
        await message.answer(
            "❗ Noto'g'ri telefon raqam formati.\n"
            "Iltimos, +998XXXXXXXXX formatida kiriting."
        )
        return

    await _save_specialist(message, state, phone)


async def _save_specialist(message: Message, state: FSMContext, phone: str) -> None:
    data = await state.get_data()
    async with async_session_factory() as session:
        await create_specialist(
            session=session,
            telegram_id=message.from_user.id,
            full_name=data["full_name"],
            profession=data["profession"],
            region=data["region"],
            district=data["district"],
            phone_number=phone,
        )

    await state.clear()
    await message.answer(
        "✅ Siz muvaffaqiyatli ro'yxatdan o'tdingiz!\n\n"
        f"👤 Ism: {data['full_name']}\n"
        f"🛠 Kasb: {data['profession']}\n"
        f"📍 Viloyat: {data['region']}\n"
        f"📍 Tuman: {data['district']}\n"
        f"📞 Telefon: {phone}",
        reply_markup=main_menu_keyboard(),
    )


async def _cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "❌ Ro'yxatdan o'tish bekor qilindi.",
        reply_markup=main_menu_keyboard(),
    )
