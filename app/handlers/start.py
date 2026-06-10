from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.keyboards.reply import main_menu_keyboard

router = Router()

WELCOME_TEXT = (
    "Assalomu alaykum! 👋\n\n"
    "<b>Mutaxasis Kerak</b> botiga xush kelibsiz.\n\n"
    "Kerakli mutaxassisni toping yoki o'zingiz xizmat ko'rsatishni boshlang."
)


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        WELCOME_TEXT,
        reply_markup=main_menu_keyboard(),
        parse_mode="HTML",
    )
