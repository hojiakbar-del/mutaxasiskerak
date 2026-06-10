from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove,
)
from typing import List

REMOVE_KEYBOARD = ReplyKeyboardRemove()


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Start screen: choose role."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🔍 Mutaxassis qidiryapman")],
            [KeyboardButton(text="🛠 Men xizmat ko'rsataman")],
        ],
        resize_keyboard=True,
    )


def items_keyboard(items: List[str], add_back: bool = True) -> ReplyKeyboardMarkup:
    """Generic keyboard from a list of strings, two per row."""
    rows = []
    for i in range(0, len(items), 2):
        row = [KeyboardButton(text=items[i])]
        if i + 1 < len(items):
            row.append(KeyboardButton(text=items[i + 1]))
        rows.append(row)
    if add_back:
        rows.append([KeyboardButton(text="🔙 Orqaga")])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)


def contact_keyboard() -> ReplyKeyboardMarkup:
    """Ask user to share their contact."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📱 Raqamni ulashish", request_contact=True)],
            [KeyboardButton(text="🔙 Orqaga")],
        ],
        resize_keyboard=True,
    )


def cancel_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Bekor qilish")]],
        resize_keyboard=True,
    )
