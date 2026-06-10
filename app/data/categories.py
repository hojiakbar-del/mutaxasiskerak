from typing import Dict, List

# Category name -> list of professions
CATEGORIES: Dict[str, List[str]] = {
    "🏠 Uy ishlari": [
        "Elektrik",
        "Santexnik",
        "Payvandchi",
        "Usta",
    ],
    "🧱 Qurilish": [
        "G'isht teruvchi",
        "Suvoqchi",
        "Kafelchi",
    ],
    "🌾 Qishloq xo'jaligi": [
        "Traktorchi",
        "Veterinar",
        "Kombaynchi",
    ],
    "📚 Ta'lim": [
        "Ingliz tili o'qituvchisi",
        "Matematika o'qituvchisi",
    ],
    "💻 IT": [
        "Dasturchi",
    ],
    "🧵 Boshqalar": [
        "Tikuvchi",
    ],
}

# Flat list of all professions
ALL_PROFESSIONS: List[str] = [
    profession
    for professions in CATEGORIES.values()
    for profession in professions
]
