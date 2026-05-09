"""
Утилиты для работы с Google Sheets.
Каждый пользователь получает собственный лист.
"""
import logging
from datetime import datetime
from typing import Optional

import gspread
from google.oauth2.service_account import Credentials

from config import (
    GOOGLE_CREDENTIALS_FILE,
    GOOGLE_SPREADSHEET_ID,
    SHEET_HEADERS,
)

logger = logging.getLogger(__name__)

SCOPES = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive",
]


def get_client() -> gspread.Client:
    """Авторизация в Google Sheets."""
    import json, os
    creds_json = os.getenv("GOOGLE_CREDENTIALS_JSON")
    if creds_json:
        creds = Credentials.from_service_account_info(
            json.loads(creds_json), scopes=SCOPES
        )
    else:
        creds = Credentials.from_service_account_file(
            GOOGLE_CREDENTIALS_FILE, scopes=SCOPES
        )
    return gspread.authorize(creds)


def get_or_create_sheet(user_id: int, username: str) -> gspread.Worksheet:
    """
    Возвращает лист пользователя или создаёт новый.
    Имя листа: "ID_username".
    """
    client = get_client()
    spreadsheet = client.open_by_key(GOOGLE_SPREADSHEET_ID)

    sheet_name = f"{user_id}_{username or 'user'}"

    try:
        sheet = spreadsheet.worksheet(sheet_name)
    except gspread.WorksheetNotFound:
        sheet = spreadsheet.add_worksheet(
            title=sheet_name, rows=10000, cols=len(SHEET_HEADERS)
        )
        # Добавляем заголовки
        sheet.append_row(SHEET_HEADERS)
        # Форматируем заголовок (жирный)
        sheet.format("A1:I1", {"textFormat": {"bold": True}})
        logger.info(f"Создан новый лист: {sheet_name}")

    return sheet


def add_transaction(
    user_id: int,
    username: str,
    transaction_type: str,
    category: str,
    description: str,
    amount: float,
    payment_method: str,
    comment: Optional[str] = "",
) -> bool:
    """Добавляет транзакцию в таблицу пользователя."""
    try:
        sheet = get_or_create_sheet(user_id, username)
        row = [
            datetime.now().strftime("%d.%m.%Y %H:%M"),
            transaction_type,
            category,
            description,
            amount if transaction_type == "Доход" else -amount,
            payment_method,
            comment or "",
            username or str(user_id),
            user_id,
        ]
        sheet.append_row(row)
        logger.info(f"Транзакция добавлена для user {user_id}")
        return True
    except Exception as e:
        logger.error(f"Ошибка записи транзакции: {e}")
        return False


def get_transactions(
    user_id: int, username: str, days: Optional[int] = None
) -> list[dict]:
    """
    Возвращает транзакции пользователя.
    days=None → все, days=7 → за последние 7 дней.
    """
    try:
        sheet = get_or_create_sheet(user_id, username)
        records = sheet.get_all_records()

        if not records:
            return []

        if days is not None:
            cutoff = datetime.now().timestamp() - days * 86400
            filtered = []
            for r in records:
                try:
                    dt = datetime.strptime(r["Дата"], "%d.%m.%Y %H:%M")
                    if dt.timestamp() >= cutoff:
                        filtered.append(r)
                except ValueError:
                    continue
            return filtered

        return records
    except Exception as e:
        logger.error(f"Ошибка получения транзакций: {e}")
        return []


def export_to_csv(user_id: int, username: str) -> Optional[str]:
    """Экспортирует данные пользователя в CSV-строку."""
    import csv
    import io

    records = get_transactions(user_id, username)
    if not records:
        return None

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=SHEET_HEADERS)
    writer.writeheader()
    writer.writerows(records)
    return output.getvalue()
