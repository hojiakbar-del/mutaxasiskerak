from sqlalchemy.exc import IntegrityError

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.database.db import async_session_factory
from app.keyboards.callbacks import JobDoneCallback, RateCallback, SkipCommentCallback
from app.keyboards.inline import rating_stars_keyboard, skip_comment_keyboard
from app.keyboards.reply import main_menu_keyboard
from app.services.matching_service import (
    create_review,
    get_specialist_by_id,
    has_reviewed,
)
from app.states.rating_states import RatingFlow

router = Router()
MAX_COMMENT_LENGTH = 500


@router.callback_query(JobDoneCallback.filter())
async def start_rating(
    query: CallbackQuery, callback_data: JobDoneCallback, state: FSMContext
) -> None:
    async with async_session_factory() as session:
        specialist = await get_specialist_by_id(session, callback_data.specialist_id)
        if specialist is None:
            await query.answer("Bu mutaxassis topilmadi.", show_alert=True)
            return

        if specialist.telegram_id == query.from_user.id:
            await query.answer("O'zingizni baholay olmaysiz.", show_alert=True)
            return

        already_reviewed = await has_reviewed(
            session, callback_data.specialist_id, query.from_user.id
        )

    if already_reviewed:
        await query.answer("Siz allaqachon baho bergansiz.", show_alert=True)
        return

    await state.clear()
    await query.answer()
    await query.message.answer(
        f"<b>{specialist.full_name}</b> ishiga necha yulduz berasiz?",
        parse_mode="HTML",
        reply_markup=rating_stars_keyboard(callback_data.specialist_id),
    )


@router.callback_query(RateCallback.filter())
async def choose_rating(
    query: CallbackQuery, callback_data: RateCallback, state: FSMContext
) -> None:
    await state.set_state(RatingFlow.waiting_comment)
    await state.update_data(
        specialist_id=callback_data.specialist_id,
        rating=callback_data.value,
    )
    await query.answer()
    await query.message.edit_reply_markup(reply_markup=None)
    await query.message.answer(
        f"{'⭐' * callback_data.value} qabul qilindi. Endi izoh yozishingiz mumkin:",
        reply_markup=skip_comment_keyboard(callback_data.specialist_id, callback_data.value),
    )


@router.callback_query(SkipCommentCallback.filter())
async def skip_comment(
    query: CallbackQuery, callback_data: SkipCommentCallback, state: FSMContext
) -> None:
    saved = await _save_review(
        telegram_id=query.from_user.id,
        specialist_id=callback_data.specialist_id,
        rating=callback_data.value,
        comment=None,
    )
    await state.clear()
    await query.message.edit_reply_markup(reply_markup=None)
    if not saved:
        await query.answer("Siz allaqachon baho bergansiz.", show_alert=True)
        return
    await query.answer("Rahmat!")
    await query.message.answer("✅ Bahoyingiz saqlandi.", reply_markup=main_menu_keyboard())


@router.message(RatingFlow.waiting_comment, F.text)
async def receive_comment(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    comment = (message.text or "").strip()
    if len(comment) > MAX_COMMENT_LENGTH:
        await message.answer("Izoh juda uzun. Qisqaroq yozing.")
        return

    saved = await _save_review(
        telegram_id=message.from_user.id,
        specialist_id=data["specialist_id"],
        rating=data["rating"],
        comment=comment or None,
    )
    await state.clear()
    if not saved:
        await message.answer("Siz allaqachon baho bergansiz.", reply_markup=main_menu_keyboard())
        return

    await message.answer("✅ Baho va izoh saqlandi.", reply_markup=main_menu_keyboard())


async def _save_review(
    telegram_id: int, specialist_id: int, rating: int, comment: str | None
) -> bool:
    async with async_session_factory() as session:
        try:
            await create_review(
                session=session,
                specialist_id=specialist_id,
                customer_telegram_id=telegram_id,
                rating=rating,
                comment=comment,
            )
        except IntegrityError:
            await session.rollback()
            return False
    return True

