"""
Клавиатуры и инлайн-кнопки для бота.
"""
from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardMarkup,
    KeyboardButton,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

from config import EXPENSE_CATEGORIES, INCOME_CATEGORIES, PAYMENT_METHODS


def main_menu() -> ReplyKeyboardMarkup:
    """Главное меню (reply-кнопки снизу)."""
    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text="➕ Добавить транзакцию"),
        KeyboardButton(text="📊 Отчёты"),
    )
    builder.row(
        KeyboardButton(text="📋 История"),
        KeyboardButton(text="📤 Экспорт CSV"),
    )
    builder.row(KeyboardButton(text="ℹ️ Помощь"))
    return builder.as_markup(resize_keyboard=True)


def transaction_type_kb() -> InlineKeyboardMarkup:
    """Выбор типа транзакции."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📉 Расход", callback_data="type:expense"),
        InlineKeyboardButton(text="📈 Доход", callback_data="type:income"),
    )
    builder.row(InlineKeyboardButton(text="❌ Отмена", callback_data="cancel"))
    return builder.as_markup()


def category_kb(transaction_type: str) -> InlineKeyboardMarkup:
    """Выбор категории в зависимости от типа."""
    categories = (
        EXPENSE_CATEGORIES if transaction_type == "expense" else INCOME_CATEGORIES
    )
    builder = InlineKeyboardBuilder()
    for cat in categories:
        builder.button(text=cat, callback_data=f"cat:{cat}")
    builder.adjust(2)
    builder.row(InlineKeyboardButton(text="❌ Отмена", callback_data="cancel"))
    return builder.as_markup()


def payment_method_kb() -> InlineKeyboardMarkup:
    """Выбор способа оплаты."""
    builder = InlineKeyboardBuilder()
    for method in PAYMENT_METHODS:
        builder.button(text=method, callback_data=f"pay:{method}")
    builder.adjust(2)
    builder.row(InlineKeyboardButton(text="❌ Отмена", callback_data="cancel"))
    return builder.as_markup()


def confirm_kb() -> InlineKeyboardMarkup:
    """Подтверждение транзакции."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Сохранить", callback_data="confirm:yes"),
        InlineKeyboardButton(text="✏️ Исправить", callback_data="confirm:edit"),
    )
    builder.row(InlineKeyboardButton(text="❌ Отмена", callback_data="cancel"))
    return builder.as_markup()


def skip_comment_kb() -> InlineKeyboardMarkup:
    """Кнопка пропуска комментария."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="⏭ Пропустить", callback_data="skip_comment")
    )
    return builder.as_markup()


def reports_kb() -> InlineKeyboardMarkup:
    """Меню отчётов."""
    builder = InlineKeyboardBuilder()
    builder.button(text="📅 Сегодня", callback_data="report:1")
    builder.button(text="📆 7 дней", callback_data="report:7")
    builder.button(text="🗓 Месяц", callback_data="report:30")
    builder.button(text="📊 По категориям", callback_data="report:cats")
    builder.button(text="📈 График расходов", callback_data="report:chart_expense")
    builder.button(text="📉 График доходов", callback_data="report:chart_income")
    builder.adjust(2)
    return builder.as_markup()


def history_kb() -> InlineKeyboardMarkup:
    """Меню истории."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🕐 Последние 10", callback_data="hist:10"),
        InlineKeyboardButton(text="🕑 Последние 30", callback_data="hist:30"),
    )
    builder.row(InlineKeyboardButton(text="🗂 Все записи", callback_data="hist:all"))
    return builder.as_markup()
