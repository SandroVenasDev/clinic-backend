from fastapi import HTTPException, status
from datetime import date


def calculate_age(birth_date: date):
    today = date.today()
    age = today.year - birth_date.year - (
        (today.month, today.day) < (birth_date.month, birth_date.day)
    )
    return age

def format_currency(value: float) -> str:
    return f"R$ {value:.2f}"


def ensure_responsible_is_adult(birth_date: date):
    if calculate_age(birth_date) < 18:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Responsável não pode ser menor de idade"
        )
