from aiogram.fsm.state import State, StatesGroup


class SpecialistRegistration(StatesGroup):
    full_name = State()
    category = State()
    profession = State()
    region = State()
    district = State()
    phone_number = State()


class CustomerSearch(StatesGroup):
    category = State()
    profession = State()
    region = State()
    district = State()


class PortfolioUpload(StatesGroup):
    waiting_file = State()
    waiting_caption = State()
