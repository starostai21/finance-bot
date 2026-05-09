"""
Обработчик добавления транзакции (FSM-диалог).
"""
import logging
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

from keyboards.keyboards import (
    transaction_type_kb,
    category_kb,
    payment_method_kb,
    confirm_kb,
    skip_comment_kb,
    main_menu,
)
from utils.states import TransactionFSM
from utils.sheets import add_transaction

logger = logging.getLogger(__name__)
router = Router()


def format_summary(data: dict) -> str:
    """Форматирует итоговую карточку транзакции."""
    emoji = "📉" if data["type"] == "expense" else "📈"
    type_name = "Расход" if data["type"] == "expense" else "Доход"
    sign = "-" if data["type"] == "expense" else "+"
    return (
        f"{emoji} <b>Подтверди транзакцию:</b>\n\n"
        f"📌 Тип: <b>{type_name}</b>\n"
        f"🗂 Категория: {data.get('category', '—')}\n"
        f"📝 Описание: {data.get('description', '—')}\n"
        f"💰 Сумма: <b>{sign}{data.get('amount', 0):,.2f} ₽</b>\n"
        f"💳 Оплата: {data.get('payment', '—')}\n"
        f"💬 Комментарий: {data.get('comment', 'нет')}\n"
    )


# ─── Старт диалога ────────────────────────────────────────────────────────────

@router.message(Command("add"))
@router.message(F.text == "➕ Добавить транзакцию")
async def start_add(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(TransactionFSM.choosing_type)
    await message.answer(
        "📊 <b>Добавление транзакции</b>\n\nВыбери тип:",
        reply_markup=transaction_type_kb(),
    )


# ─── Выбор типа ───────────────────────────────────────────────────────────────

@router.callback_query(TransactionFSM.choosing_type, F.data.startswith("type:"))
async def choose_type(callback: CallbackQuery, state: FSMContext):
    tx_type = callback.data.split(":")[1]  # "expense" | "income"
    await state.update_data(type=tx_type)
    await state.set_state(TransactionFSM.choosing_category)

    label = "расхода" if tx_type == "expense" else "дохода"
    await callback.message.edit_text(
        f"🗂 Выбери категорию <b>{label}</b>:",
        reply_markup=category_kb(tx_type),
    )


# ─── Выбор категории ──────────────────────────────────────────────────────────

@router.callback_query(TransactionFSM.choosing_category, F.data.startswith("cat:"))
async def choose_category(callback: CallbackQuery, state: FSMContext):
    category = callback.data.split(":", 1)[1]
    await state.update_data(category=category)
    await state.set_state(TransactionFSM.entering_description)
    await callback.message.edit_text(
        f"✅ Категория: <b>{category}</b>\n\n"
        "📝 Введи <b>описание</b> транзакции (например, «Обед в кафе»):"
    )


# ─── Описание ────────────────────────────────────────────────────────────────

@router.message(TransactionFSM.entering_description)
async def enter_description(message: Message, state: FSMContext):
    if not message.text or len(message.text.strip()) < 2:
        await message.answer("⚠️ Описание слишком короткое. Введи хотя бы 2 символа:")
        return
    await state.update_data(description=message.text.strip())
    await state.set_state(TransactionFSM.entering_amount)
    await message.answer("💰 Введи <b>сумму</b> (только число, например: 1500 или 49.90):")


# ─── Сумма ───────────────────────────────────────────────────────────────────

@router.message(TransactionFSM.entering_amount)
async def enter_amount(message: Message, state: FSMContext):
    raw = message.text.replace(",", ".").replace(" ", "").strip()
    try:
        amount = float(raw)
        if amount <= 0:
            raise ValueError
    except ValueError:
        await message.answer("⚠️ Некорректная сумма. Введи положительное число, например: <code>1500</code> или <code>49.90</code>:")
        return

    await state.update_data(amount=amount)
    await state.set_state(TransactionFSM.choosing_payment)
    await message.answer(
        f"✅ Сумма: <b>{amount:,.2f} ₽</b>\n\n"
        "💳 Выбери <b>способ оплаты</b>:",
        reply_markup=payment_method_kb(),
    )


# ─── Способ оплаты ────────────────────────────────────────────────────────────

@router.callback_query(TransactionFSM.choosing_payment, F.data.startswith("pay:"))
async def choose_payment(callback: CallbackQuery, state: FSMContext):
    payment = callback.data.split(":", 1)[1]
    await state.update_data(payment=payment)
    await state.set_state(TransactionFSM.entering_comment)
    await callback.message.edit_text(
        f"✅ Способ оплаты: <b>{payment}</b>\n\n"
        "💬 Добавь <b>комментарий</b> (необязательно):",
        reply_markup=skip_comment_kb(),
    )


# ─── Комментарий ──────────────────────────────────────────────────────────────

@router.message(TransactionFSM.entering_comment)
async def enter_comment(message: Message, state: FSMContext):
    await state.update_data(comment=message.text.strip())
    await _show_confirm(message, state)


@router.callback_query(TransactionFSM.entering_comment, F.data == "skip_comment")
async def skip_comment(callback: CallbackQuery, state: FSMContext):
    await state.update_data(comment="")
    await _show_confirm(callback.message, state, edit=True)


async def _show_confirm(message: Message, state: FSMContext, edit: bool = False):
    await state.set_state(TransactionFSM.confirming)
    data = await state.get_data()
    text = format_summary(data)
    if edit:
        await message.edit_text(text, reply_markup=confirm_kb())
    else:
        await message.answer(text, reply_markup=confirm_kb())


# ─── Подтверждение ────────────────────────────────────────────────────────────

@router.callback_query(TransactionFSM.confirming, F.data == "confirm:yes")
async def confirm_save(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    user = callback.from_user

    type_name = "Доход" if data["type"] == "income" else "Расход"

    success = add_transaction(
        user_id=user.id,
        username=user.username or user.first_name,
        transaction_type=type_name,
        category=data["category"],
        description=data["description"],
        amount=data["amount"],
        payment_method=data["payment"],
        comment=data.get("comment", ""),
    )

    await state.clear()

    if success:
        sign = "+" if data["type"] == "income" else "-"
        await callback.message.edit_text(
            f"✅ <b>Сохранено!</b>\n\n"
            f"{data['category']} — <b>{sign}{data['amount']:,.2f} ₽</b>\n"
            f"📝 {data['description']}",
        )
        await callback.message.answer(
            "Отлично! Что дальше?", reply_markup=main_menu()
        )
    else:
        await callback.message.edit_text(
            "❌ Ошибка сохранения. Проверь подключение к Google Sheets."
        )


@router.callback_query(TransactionFSM.confirming, F.data == "confirm:edit")
async def confirm_edit(callback: CallbackQuery, state: FSMContext):
    """Вернуться к началу."""
    await state.clear()
    await state.set_state(TransactionFSM.choosing_type)
    await callback.message.edit_text(
        "🔄 Начнём заново. Выбери тип:",
        reply_markup=transaction_type_kb(),
    )


# ─── Отмена из любого места ───────────────────────────────────────────────────

@router.callback_query(F.data == "cancel")
async def cancel(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("❌ Операция отменена.")
    await callback.message.answer("Главное меню:", reply_markup=main_menu())
