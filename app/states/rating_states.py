from aiogram.fsm.state import State, StatesGroup


class RatingFlow(StatesGroup):
    waiting_comment = State()

