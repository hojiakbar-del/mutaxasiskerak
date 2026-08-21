from pathlib import Path

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Contact, Document, Message, PhotoSize

from app.data.categories import CATEGORIES
from app.data.regions import ALL_REGIONS, REGIONS
from app.database.db import async_session_factory
from app.keyboards.callbacks import SpecialistPortfolioCallback
from app.keyboards.inline import specialist_portfolio_keyboard, specialist_profile_keyboard
from app.keyboards.reply import (
    cancel_keyboard,
    contact_keyboard,
    items_keyboard,
    main_menu_keyboard,
)
from app.services.matching_service import (
    create_portfolio_item,
    create_specialist,
    get_portfolio_items,
    get_specialist_by_id,
    get_specialist_by_telegram_id,
    specialist_exists,
)
from app.states.registration_states import PortfolioUpload, SpecialistRegistration
from app.utils.validators import is_valid_full_name, is_valid_phone, normalize_phone

router = Router()
CATEGORY_NAMES = list(CATEGORIES.keys())
UPLOAD_DIR = Path("uploads") / "portfolio"
PORTFOLIO_PAGE_SIZE = 5


@router.message(F.text == "🛠 Men xizmat ko'rsataman")
async def start_specialist_registration(message: Message, state: FSMContext) -> None:
    # Check registration - race condition is handled by database unique constraint on telegram_id
    async with async_session_factory() as session:
        already_registered = await specialist_exists(session, message.from_user.id)
    if already_registered:
        await message.answer("✅ Siz allaqachon ro'yxatdan o'tgansiz.", reply_markup=main_menu_keyboard())
        return
    await state.set_state(SpecialistRegistration.full_name)
    await message.answer(
        "Ismingiz va familiyangizni kiriting:\n<i>Misol: Akmal Toshmatov</i>",
        reply_markup=cancel_keyboard(),
        parse_mode="HTML",
    )


@router.message(F.text == "📁 Portfolio")
async def open_my_portfolio(message: Message, state: FSMContext) -> None:
    await state.clear()
    async with async_session_factory() as session:
        specialist = await get_specialist_by_telegram_id(session, message.from_user.id)
    if specialist is None:
        await message.answer(
            "Portfolio bo'limi uchun avval mutaxassis sifatida ro'yxatdan o'ting.",
            reply_markup=main_menu_keyboard(),
        )
        return
    await _show_portfolio_page(message, specialist.id, page=1)


@router.callback_query(F.data.startswith("portfolio_upload:"))
async def begin_portfolio_upload(query: CallbackQuery, state: FSMContext) -> None:
    try:
        specialist_id = int(query.data.split(":", 1)[1])
    except (ValueError, IndexError):
        await query.answer("Noto'g'ri so'rov.", show_alert=True)
        return
    async with async_session_factory() as session:
        specialist = await get_specialist_by_telegram_id(session, query.from_user.id)
    if specialist is None or specialist.id != specialist_id:
        await query.answer("Bu portfolio sizga tegishli emas.", show_alert=True)
        return
    await state.set_state(PortfolioUpload.waiting_file)
    await state.update_data(specialist_id=specialist_id)
    await query.answer()
    await query.message.answer(
        "Portfolio uchun surat, hujjat yoki video yuboring."
    )


@router.callback_query(F.data.startswith("portfolio_page:"))
async def open_portfolio_page(query: CallbackQuery) -> None:
    try:
        _, specialist_id_str, page_str = query.data.split(":")
        specialist_id = int(specialist_id_str)
        page = int(page_str)
    except (ValueError, IndexError):
        await query.answer("Noto'g'ri so'rov.", show_alert=True)
        return
    await query.answer()
    await _show_portfolio_page(query.message, specialist_id, page)


@router.callback_query(SpecialistPortfolioCallback.filter())
async def open_specialist_portfolio(
    query: CallbackQuery, callback_data: SpecialistPortfolioCallback
) -> None:
    await query.answer()
    await _show_portfolio_page(query.message, callback_data.specialist_id, page=1)


@router.message(PortfolioUpload.waiting_file, F.photo)
async def receive_portfolio_photo(message: Message, state: FSMContext) -> None:
    await _save_portfolio_media(message, state, message.photo[-1], "photo")


@router.message(PortfolioUpload.waiting_file, F.document)
async def receive_portfolio_document(message: Message, state: FSMContext) -> None:
    await _save_portfolio_media(message, state, message.document, "document")


@router.message(PortfolioUpload.waiting_file, F.video)
async def receive_portfolio_video(message: Message, state: FSMContext) -> None:
    await _save_portfolio_media(message, state, message.video, "video")


async def _save_portfolio_media(message: Message, state: FSMContext, media, media_type: str) -> None:
    data = await state.get_data()
    specialist_id = data.get("specialist_id")
    if not specialist_id:
        await message.answer("Portfolio sessiyasi topilmadi.")
        await state.clear()
        return

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    file_id = media.file_id
    file_path = None

    try:
        bot_file = await message.bot.get_file(file_id)
        suffix = ".bin"
        if media_type == "photo":
            suffix = ".jpg"
        elif media_type == "document":
            if getattr(media, "file_name", None):
                # Sanitize filename - only extract extension to prevent path traversal
                original_name = Path(media.file_name).name  # Remove any directory components
                suffix = Path(original_name).suffix or ".bin"
                # Whitelist safe extensions
                allowed_extensions = {".pdf", ".doc", ".docx", ".jpg", ".jpeg", ".png", ".bin"}
                if suffix.lower() not in allowed_extensions:
                    suffix = ".bin"
        elif media_type == "video":
            suffix = ".mp4"
        local_name = f"{specialist_id}_{media.file_unique_id}{suffix}"
        local_path = UPLOAD_DIR / local_name
        await message.bot.download_file(bot_file.file_path, destination=local_path)
        file_path = str(local_path)
    except Exception as e:
        # Log the error for debugging but don't expose details to user
        import logging
        logging.error(f"Portfolio file download failed: {e}")
        file_path = None

    caption = None
    if message.caption:
        caption = message.caption[:255]

    async with async_session_factory() as session:
        await create_portfolio_item(
            session=session,
            specialist_id=specialist_id,
            file_id=file_id,
            media_type=media_type,
            caption=caption,
            file_path=file_path,
        )

    await state.clear()
    await message.answer(
        "✅ Portfolio fayli saqlandi.",
        reply_markup=main_menu_keyboard(),
    )


async def _show_portfolio_page(message: Message, specialist_id: int, page: int) -> None:
    async with async_session_factory() as session:
        specialist = await get_specialist_by_id(session, specialist_id)
        if specialist is None:
            await message.answer(
                "Bu portfolio hozircha tayyorlanmoqda.",
                reply_markup=main_menu_keyboard(),
            )
            return

        items = await get_portfolio_items(session, specialist_id)

    total = len(items)
    if total == 0:
        await message.answer(
            "📁 Portfolio hali bo'sh.\nBirinchi faylni yuklash uchun tugmadan foydalaning.",
            reply_markup=specialist_portfolio_keyboard(specialist_id),
        )
        return

    pages = max(1, (total + PORTFOLIO_PAGE_SIZE - 1) // PORTFOLIO_PAGE_SIZE)
    page = max(1, min(page, pages))
    start = (page - 1) * PORTFOLIO_PAGE_SIZE
    end = start + PORTFOLIO_PAGE_SIZE
    current_items = items[start:end]
    has_next = page < pages

    await message.answer(
        f"📁 <b>{specialist.full_name}</b> portfolioi\nSahifa: <b>{page}/{pages}</b>",
        parse_mode="HTML",
        reply_markup=specialist_portfolio_keyboard(
            specialist_id=specialist_id,
            page=page,
            has_next=has_next,
        ),
    )

    for item in current_items:
        caption = item.caption or "Portfolio fayli"
        if item.media_type == "photo":
            await message.answer_photo(item.file_id, caption=caption)
        elif item.media_type == "video":
            await message.answer_video(item.file_id, caption=caption)
        else:
            await message.answer_document(item.file_id, caption=caption)


@router.message(F.text == "⭐ Baholash")
async def rate_my_profile(message: Message) -> None:
    async with async_session_factory() as session:
        specialist = await get_specialist_by_telegram_id(session, message.from_user.id)
    if specialist is None:
        await message.answer("Avval mutaxassis sifatida ro'yxatdan o'ting.", reply_markup=main_menu_keyboard())
        return
    await message.answer(
        f"👤 {specialist.full_name}\n"
        f"Kasb: {specialist.profession}\n"
        f"Bu joyga keyin o'zingizni baholash logikasi ulanadi.",
        reply_markup=specialist_profile_keyboard(specialist.id),
    )


@router.message(SpecialistRegistration.full_name)
async def process_full_name(message: Message, state: FSMContext) -> None:
    if message.text == "❌ Bekor qilish":
        await _cancel(message, state)
        return
    name = (message.text or "").strip()
    if not is_valid_full_name(name):
        await message.answer("❗ Iltimos, to'liq ism va familiyangizni kiriting (kamida 2 so'z).")
        return
    await state.update_data(full_name=name)
    await state.set_state(SpecialistRegistration.category)
    await message.answer("Kasb turini tanlang:", reply_markup=items_keyboard(CATEGORY_NAMES))


@router.message(SpecialistRegistration.category)
async def process_category(message: Message, state: FSMContext) -> None:
    if message.text == "🔙 Orqaga":
        await state.set_state(SpecialistRegistration.full_name)
        await message.answer("Ismingiz va familiyangizni kiriting:", reply_markup=cancel_keyboard())
        return
    if message.text == "❌ Bekor qilish":
        await _cancel(message, state)
        return
    if message.text not in CATEGORIES:
        await message.answer("❗ Iltimos, ro'yxatdan kasb turini tanlang.")
        return
    await state.update_data(category=message.text)
    await state.set_state(SpecialistRegistration.profession)
    await message.answer("Kasb(mutaxassislik)ingizni tanlang:", reply_markup=items_keyboard(CATEGORIES[message.text]))


@router.message(SpecialistRegistration.profession)
async def process_profession(message: Message, state: FSMContext) -> None:
    if message.text == "🔙 Orqaga":
        await state.set_state(SpecialistRegistration.category)
        await message.answer("Kasb turini tanlang:", reply_markup=items_keyboard(CATEGORY_NAMES))
        return
    if message.text == "❌ Bekor qilish":
        await _cancel(message, state)
        return
    data = await state.get_data()
    if message.text not in CATEGORIES.get(data.get("category", ""), []):
        await message.answer("❗ Iltimos, ro'yxatdan kasb tanlang.")
        return
    await state.update_data(profession=message.text)
    await state.set_state(SpecialistRegistration.region)
    await message.answer("Viloyatingizni tanlang:", reply_markup=items_keyboard(ALL_REGIONS))


@router.message(SpecialistRegistration.region)
async def process_region(message: Message, state: FSMContext) -> None:
    if message.text == "🔙 Orqaga":
        data = await state.get_data()
        await state.set_state(SpecialistRegistration.profession)
        await message.answer(
            "Kasb(mutaxassislik)ingizni tanlang:",
            reply_markup=items_keyboard(CATEGORIES.get(data.get("category", ""), [])),
        )
        return
    if message.text == "❌ Bekor qilish":
        await _cancel(message, state)
        return
    if message.text not in REGIONS:
        await message.answer("❗ Iltimos, ro'yxatdan viloyat tanlang.")
        return
    await state.update_data(region=message.text)
    await state.set_state(SpecialistRegistration.district)
    await message.answer("Tumaningizni tanlang:", reply_markup=items_keyboard(REGIONS[message.text]))


@router.message(SpecialistRegistration.district)
async def process_district(message: Message, state: FSMContext) -> None:
    if message.text == "🔙 Orqaga":
        await state.set_state(SpecialistRegistration.region)
        await message.answer("Viloyatingizni tanlang:", reply_markup=items_keyboard(ALL_REGIONS))
        return
    if message.text == "❌ Bekor qilish":
        await _cancel(message, state)
        return
    data = await state.get_data()
    if message.text not in REGIONS.get(data.get("region", ""), []):
        await message.answer("❗ Iltimos, ro'yxatdan tuman tanlang.")
        return
    await state.update_data(district=message.text)
    await state.set_state(SpecialistRegistration.phone_number)
    await message.answer(
        "Telefon raqamingizni ulashing yoki qo'lda kiriting:\n<i>Misol: +998901234567</i>",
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
        await state.set_state(SpecialistRegistration.district)
        await message.answer(
            "Tumaningizni tanlang:",
            reply_markup=items_keyboard(REGIONS.get(data.get("region", ""), [])),
        )
        return
    if message.text == "❌ Bekor qilish":
        await _cancel(message, state)
        return
    phone = normalize_phone(message.text or "")
    if not is_valid_phone(phone):
        await message.answer("❗ Noto'g'ri telefon raqam formati. Iltimos, +998XXXXXXXXX formatida kiriting.")
        return
    await _save_specialist(message, state, phone)


async def _save_specialist(message: Message, state: FSMContext, phone: str) -> None:
    data = await state.get_data()
    async with async_session_factory() as session:
        try:
            await create_specialist(
                session=session,
                telegram_id=message.from_user.id,
                full_name=data["full_name"],
                profession=data["profession"],
                region=data["region"],
                district=data["district"],
                phone_number=phone,
            )
        except Exception:
            # Handle race condition - user already registered in another session
            await state.clear()
            await message.answer(
                "❗ Siz allaqachon ro'yxatdan o'tgansiz.",
                reply_markup=main_menu_keyboard(),
            )
            return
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
    await message.answer("❌ Ro'yxatdan o'tish bekor qilindi.", reply_markup=main_menu_keyboard())
