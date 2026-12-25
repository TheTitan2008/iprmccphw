import json
from pathlib import Path

SCHEDULE = json.loads(Path(__file__).with_name("schedule.json").read_text(encoding="utf-8"))
DATA = json.loads(Path(__file__).with_name("stats.json").read_text(encoding="utf-8"))


def ping() -> str:
    """Проверить связь с сервером"""
    return "pong"


def lookup_club_room(club_id: str) -> str:
    """Найти аудиторию клуба по точному идентификатору"""
    for club in SCHEDULE:
        if club["club_id"] == club_id:
            return club["room"]
    return "Клуб не найден"


def hse(section: int = 0, number: int = 0, year: int = 0) -> str:
    """Статистика ВШЭ. Без аргументов покажи меню. section 1 — рейтинги ПМИ, 2 — экзамены, 3 — коллоквиумы. year — первый год учебного года. Для разделов 2 и 3 сначала вызови с одним section, затем выбери number из меню. Если данных для выбора недостаточно, уточни запрос."""
    key = str(year)
    if section == 1:
        if not year:
            return "Выбери год от 2018 до 2025. Например, 2025 означает 2025/26."
        return DATA["ratings"].get(key, "За этот год рейтинга нет. Доступны годы с 2018 по 2025.")

    if section == 2:
        if not number:
            return DATA["exams"]
        if number == 13:
            return DATA["independent"].get(key, "Для независимых экзаменов выбери 2014, 2015, 2022, 2023 или 2025.")
        if not 1 <= number <= 12:
            return "Такого номера нет.\n\n" + DATA["exams"]
        if key not in DATA["exam_tables"]:
            return "Выбери 2023, 2024 или 2025. Год 2025 означает 2025/26."
        return DATA["exam_tables"][key][str(number)]

    if section == 3:
        if not number:
            return DATA["colloquiums"]
        tables = DATA["col_tables"].get(str(number))
        if not tables:
            return "Такого номера нет.\n\n" + DATA["colloquiums"]
        if key in tables:
            return tables[key]
        if number == 1:
            return "По дискретной математике выбери 2025 или 2026."
        if number == 2:
            return "По матанализу есть только 2025/26. Выбери 2025."
        if number in (7, 8):
            return "Выбери 2024 или 2025."
        return "Выбери 2023, 2024 или 2025."

    return DATA["menu"]
