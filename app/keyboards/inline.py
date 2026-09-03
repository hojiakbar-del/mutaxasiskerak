from typing import List

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app.keyboards.callbacks import (
    JobDoneCallback,
    RateCallback,
    SkipCommentCallback,
    SpecialistPortfolioCallback,
    SpecialistPortfolioPageCallback,
    SpecialistProfileCallback,
    SpecialistSearchPageCallback,
)


def categories_inline(categories: List[str]) -> InlineKeyboardMarkup:
    buttons = [[InlineKeyboardButton(text=cat, callback_data=f"cat:{cat}")] for cat in categories]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def professions_inline(professions: List[str]) -> InlineKeyboardMarkup:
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


def job_done_keyboard(specialist_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Ish bajarildi",
                    callback_data=JobDoneCallback(specialist_id=specialist_id).pack(),
                ),
                InlineKeyboardButton(
                    text="⭐ Baholash",
                    callback_data=RateCallback(specialist_id=specialist_id, value=5).pack(),
                ),
            ],
            [
                InlineKeyboardButton(
                    text="📁 Portfolio",
                    callback_data=SpecialistPortfolioCallback(specialist_id=specialist_id).pack(),
                )
            ],
        ]
    )


def specialist_profile_keyboard(specialist_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⭐ Baholash",
                    callback_data=JobDoneCallback(specialist_id=specialist_id).pack(),
                )
            ],
            [
                InlineKeyboardButton(
                    text="📁 Portfolio",
                    callback_data=SpecialistPortfolioCallback(specialist_id=specialist_id).pack(),
                )
            ],
        ]
    )


def specialist_portfolio_keyboard(
    specialist_id: int, page: int = 1, has_next: bool = False
) -> InlineKeyboardMarkup:
    nav_row = [
        InlineKeyboardButton(
            text="📤 Portfolio yuklash",
            callback_data=f"portfolio_upload:{specialist_id}",
        )
    ]
    if page > 1:
        nav_row.append(
            InlineKeyboardButton(
                text="⬅️ Oldingi bet",
                callback_data=f"portfolio_page:{specialist_id}:{page - 1}",
            )
        )
    if has_next:
        nav_row.append(
            InlineKeyboardButton(
                text="2-bet",
                callback_data=f"portfolio_page:{specialist_id}:{page + 1}",
            )
        )
    return InlineKeyboardMarkup(
        inline_keyboard=[
            nav_row,
            [
                InlineKeyboardButton(
                    text="👤 Profilda ko'rish",
                    callback_data=SpecialistProfileCallback(specialist_id=specialist_id).pack(),
                )
            ],
        ]
    )


def portfolio_items_pagination_keyboard(
    specialist_id: int, page: int, has_next: bool
) -> InlineKeyboardMarkup:
    row = []
    if page > 1:
        row.append(
            InlineKeyboardButton(
                text="⬅️ Oldingi bet",
                callback_data=f"portfolio_page:{specialist_id}:{page - 1}",
            )
        )
    if has_next:
        row.append(
            InlineKeyboardButton(
                text="2-bet",
                callback_data=f"portfolio_page:{specialist_id}:{page + 1}",
            )
        )
    return InlineKeyboardMarkup(inline_keyboard=[row] if row else [])


def search_pagination_keyboard(
    profession: str, region: str, district: str, page: int, has_next: bool
) -> InlineKeyboardMarkup:
    nav_row = []
    if page > 1:
        nav_row.append(
            InlineKeyboardButton(
                text="⬅️ Oldingi",
                callback_data=SpecialistSearchPageCallback(
                    profession=profession,
                    region=region,
                    district=district,
                    page=page - 1,
                ).pack(),
            )
        )
    if has_next:
        nav_row.append(
            InlineKeyboardButton(
                text="Keyingi ➡️",
                callback_data=SpecialistSearchPageCallback(
                    profession=profession,
                    region=region,
                    district=district,
                    page=page + 1,
                ).pack(),
            )
        )
    return InlineKeyboardMarkup(inline_keyboard=[nav_row] if nav_row else [])


def rating_stars_keyboard(specialist_id: int) -> InlineKeyboardMarkup:
    row = [
        InlineKeyboardButton(
            text="⭐" * value,
            callback_data=RateCallback(specialist_id=specialist_id, value=value).pack(),
        )
        for value in range(1, 6)
    ]
    return InlineKeyboardMarkup(inline_keyboard=[row])


def skip_comment_keyboard(specialist_id: int, value: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⏭ Izohsiz yuborish",
                    callback_data=SkipCommentCallback(specialist_id=specialist_id, value=value).pack(),
                )
            ]
        ]
    )
