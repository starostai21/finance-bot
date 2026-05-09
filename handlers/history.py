"""
Обработчик истории транзакций.
"""
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery

from keyboards.keyboards import history_kb, main_menu
from utils.sheets import get_transactions

router = Router()

MAX_MSG_LEN = 4000  # Лимит Telegram


def _format_record(r: dict, idx: int) -> str:
    amount = float(r.get("Сумма", 0))
    sign = "+" if amount >= 0 else ""
    return (
        f"{idx}. {r.get('Дата', '—')}\n"
        f"   {r.get('Тип', '—')} · {r.get('Категория', '—')}\n"
        f"   {r.get('Описание', '—')}\n"
        f"   <b>{sign}{amount:,.2f} ₽</b> · {r.get('Способ оплаты', '—')}\n"
        + (f"   💬 {r['Комментарий']}\n" if r.get("Комментарий") else "")
    )


def _paginate(text: str, max_len: int = MAX_MSG_LEN) -> list[str]:
    """Разбивает длинный текст на части."""
    parts = []
    while len(text) > max_len:
        split_at = text.rfind("\n", 0, max_len)
        if split_at == -1:
            split_at = max_len
        parts.append(text[:split_at])
        text = text[split_at:]
    parts.append(text)
    return parts


@router.message(Command("history"))
@router.message(F.text == "📋 История")
async def show_history_menu(message: Message):
    await message.answer("📋 <b>История транзакций</b>\n\nВыбери период:", reply_markup=history_kb())


@router.callback_query(F.data.startswith("hist:"))
async def handle_history(callback: CallbackQuery):
    await callback.answer()
    user = callback.from_user
    action = callback.data.split(":", 1)[1]

    records = get_transactions(user.id, user.username or user.first_name)

    if not records:
        await callback.message.answer("📭 Записей нет.")
        await callback.message.answer("Главное меню:", reply_markup=main_menu())
        return

    if action == "10":
        records = records[-10:]
        title = "🕐 Последние 10 операций"
    elif action == "30":
        records = records[-30:]
        title = "🕑 Последние 30 операций"
    else:
        title = f"🗂 Все операции ({len(records)} шт.)"

    lines = [f"<b>{title}</b>\n"]
    for i, r in enumerate(reversed(records), 1):
        lines.append(_format_record(r, i))

    full_text = "\n".join(lines)
    pages = _paginate(full_text)

    for page in pages:
        await callback.message.answer(page)

    await callback.message.answer("Что дальше?", reply_markup=main_menu())
