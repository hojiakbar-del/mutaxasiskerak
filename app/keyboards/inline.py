from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from typing import List


def categories_inline(categories: List[str]) -> InlineKeyboardMarkup:
    """Inline keyboard for category selection."""
    buttons = [
        [InlineKeyboardButton(text=cat, callback_data=f"cat:{cat}")]
        for cat in categories
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def professions_inline(professions: List[str]) -> InlineKeyboardMarkup:
    """Inline keyboard for profession selection."""
    rows = []
    for i in range(0, len(professions), 2):
        row = [InlineKeyboardButton(text=professions[i], callback_data=f"prof:{professions[i]}")]
        if i + 1 < len(professions):
            row.append(
                InlineKeyboardButton(text=professions[i + 1], callback_data=f"prof:{professions[i + 1]}")
            )
        rows.append(row)
    rows.append([InlineKeyboardButton(text="🔙 Orqaga", callback_data="back:category")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
