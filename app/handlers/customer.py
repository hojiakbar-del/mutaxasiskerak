from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.data.categories import CATEGORIES
from app.data.regions import REGIONS, ALL_REGIONS
from app.keyboards.reply import items_keyboard, main_menu_keyboard
from app.states.registration_states import CustomerSearch

router = Router()

CATEGORY_NAMES = list(CATEGORIES.keys())


@router.message(F.text == "🔍 Mutaxassis qidiryapman")
async def start_search(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(CustomerSearch.category)
    await message.answer(
        "Qaysi sohadagi mutaxassisni qidiryapsiz?",
        reply_markup=items_keyboard(CATEGORY_NAMES, add_back=True),
    )


@router.message(F.text == "📊 Dashboard")
async def go_dashboard(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "Dashboard menyusi mutaxassislar uchun.",
        reply_markup=main_menu_keyboard(),
    )


@router.message(CustomerSearch.category)
async def search_category(message: Message, state: FSMContext) -> None:
    if message.text not in CATEGORIES:
        await message.answer("❗ Iltimos, ro'yxatdan soha tanlang.")
        return


    await state.update_data(category=message.text)
    professions = CATEGORIES[message.text]
    await state.set_state(CustomerSearch.profession)
    await message.answer(
        "Kasb turini tanlang:",
        reply_markup=items_keyboard(professions),
    )


@router.message(CustomerSearch.profession)
async def search_profession(message: Message, state: FSMContext) -> None:
    if message.text == "🔙 Orqaga":
        await state.set_state(CustomerSearch.category)
        await message.answer(
            "Qaysi sohadagi mutaxassisni qidiryapsiz?",
            reply_markup=items_keyboard(CATEGORY_NAMES, add_back=False),
        )
        return

    data = await state.get_data()
    allowed = CATEGORIES.get(data.get("category", ""), [])
    if message.text not in allowed:
        await message.answer("❗ Iltimos, ro'yxatdan kasb tanlang.")
        return

    await state.update_data(profession=message.text)
    await state.set_state(CustomerSearch.region)
    await message.answer(
        "Qaysi viloyatda mutaxassis kerak?",
        reply_markup=items_keyboard(ALL_REGIONS),
    )


@router.message(CustomerSearch.region)
async def search_region(message: Message, state: FSMContext) -> None:
    if message.text == "🔙 Orqaga":
        data = await state.get_data()
        professions = CATEGORIES.get(data.get("category", ""), [])
        await state.set_state(CustomerSearch.profession)
        await message.answer(
            "Kasb turini tanlang:",
            reply_markup=items_keyboard(professions),
        )
        return

    if message.text not in REGIONS:
        await message.answer("❗ Iltimos, ro'yxatdan viloyat tanlang.")
        return

    await state.update_data(region=message.text)
    districts = REGIONS[message.text]
    await state.set_state(CustomerSearch.district)
    await message.answer(
        "Qaysi tumanda mutaxassis kerak?",
        reply_markup=items_keyboard(districts),
    )


@router.message(CustomerSearch.district)
async def search_district(message: Message, state: FSMContext) -> None:
    if message.text == "🔙 Orqaga":
        await state.set_state(CustomerSearch.region)
        await message.answer(
            "Qaysi viloyatda mutaxassis kerak?",
            reply_markup=items_keyboard(ALL_REGIONS),
        )
        return

    data = await state.get_data()
    region = data.get("region", "")
    if message.text not in REGIONS.get(region, []):
        await message.answer("❗ Iltimos, ro'yxatdan tuman tanlang.")
        return

    await state.update_data(district=message.text)
    await state.clear()

    # Delegate to search handler
    from app.handlers.search import perform_search
    await perform_search(
        message=message,
        profession=data["profession"],
        region=region,
        district=message.text,
    )
