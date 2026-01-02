from datetime import datetime
import re

def validate_date(date_text: str):
    date_text = (date_text or "").strip()
    if not date_text:
        return False, "Пустая строка. Введите дату в формате ДД.ММ.ГГГГ (пример: 11.11.2025)."

    # Приводим все разделители к точке
    normalized = date_text.replace("-", ".").replace("/", ".")

    try:
        user_date = datetime.strptime(normalized, "%d.%m.%Y").date()
    except ValueError:
        return False, "Введите дату в формате ДД.ММ.ГГГГ (пример: 12.12.2025)."

    today = datetime.today().date()
    if user_date < today:
        return False, "Возможно, вы случайно ввели прошедшую дату. Введите корректное значение, в формате ДД.ММ.ГГГГ (пример: 12.12.2025). "

    return True, None

def is_valid_inn(inn: str) -> bool:
    if not inn.isdigit():
        return False

    length = len(inn)

    def check_digit(digits, coefficients):
        s = sum(int(d) * c for d, c in zip(digits, coefficients))
        return str((s % 11) % 10)

    if length == 10:
        coefficients = [2, 4, 10, 3, 5, 9, 4, 6, 8]
        return inn[-1] == check_digit(inn[:9], coefficients)
    elif length == 12:
        coefficients1 = [7, 2, 4, 10, 3, 5, 9, 4, 6, 8, 0]
        coefficients2 = [3, 7, 2, 4, 10, 3, 5, 9, 4, 6, 8, 0]
        return (inn[-2] == check_digit(inn[:11], coefficients1) and
                inn[-1] == check_digit(inn[:11], coefficients2))
    return False

def validate_inn(inn_text):
    if not inn_text.isdigit() or len(inn_text) not in (10, 12):
        return "❌ ИНН должен состоять только из 10 или 12 цифр. Попробуйте ещё раз."


    if not is_valid_inn(inn_text):
        return "❌ Неверный ИНН. Проверьте и введите снова."


    return "complete"

def validate_fio(fio: str) -> bool:
    fio = fio.strip()
    if len(fio.split()) < 2:
        return False
    return bool(re.fullmatch(r"[А-Яа-яЁёA-Za-z\s\-]+", fio))
