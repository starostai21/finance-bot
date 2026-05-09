"""
Обработчики отчётов и графиков.
"""
import logging
from collections import defaultdict

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, BufferedInputFile

from keyboards.keyboards import reports_kb, main_menu
from utils.sheets import get_transactions, export_to_csv
from reports.charts import pie_chart_by_category, bar_chart_by_day

logger = logging.getLogger(__name__)
router = Router()


def _period_label(days: int) -> str:
    if days == 1:
        return "сегодня"
    if days == 7:
        return "за 7 дней"
    return "за 30 дней"


def _build_period_report(records: list[dict], label: str) -> str:
    if not records:
        return f"📭 Нет транзакций {label}."

    income = sum(abs(float(r["Сумма"])) for r in records if r.get("Тип") == "Доход")
    expense = sum(abs(float(r["Сумма"])) for r in records if r.get("Тип") == "Расход")
    balance = income - expense
    sign = "+" if balance >= 0 else ""

    lines = [
        f"📊 <b>Отчёт {label}</b>\n",
        f"📈 Доходы:  <b>+{income:,.2f} ₽</b>",
        f"📉 Расходы: <b>-{expense:,.2f} ₽</b>",
        f"💰 Баланс:  <b>{sign}{balance:,.2f} ₽</b>",
        f"\n🔢 Всего операций: {len(records)}",
    ]
    return "\n".join(lines)


def _build_category_report(records: list[dict]) -> str:
    if not records:
        return "📭 Нет данных для отчёта по категориям."

    exp_cats: dict[str, float] = defaultdict(float)
    inc_cats: dict[str, float] = defaultdict(float)

    for r in records:
        try:
            amt = abs(float(r.get("Сумма", 0)))
            cat = r.get("Категория", "—")
            if r.get("Тип") == "Расход":
                exp_cats[cat] += amt
            else:
                inc_cats[cat] += amt
        except (ValueError, TypeError):
            pass

    lines = ["📊 <b>Отчёт по категориям</b>\n"]

    if exp_cats:
        lines.append("📉 <b>Расходы:</b>")
        for cat, amt in sorted(exp_cats.items(), key=lambda x: -x[1]):
            lines.append(f"  {cat}: <b>{amt:,.2f} ₽</b>")

    if inc_cats:
        lines.append("\n📈 <b>Доходы:</b>")
        for cat, amt in sorted(inc_cats.items(), key=lambda x: -x[1]):
            lines.append(f"  {cat}: <b>{amt:,.2f} ₽</b>")

    return "\n".join(lines)


# ─── Команды ──────────────────────────────────────────────────────────────────

@router.message(Command("report"))
@router.message(F.text == "📊 Отчёты")
async def show_reports_menu(message: Message):
    await message.answer("📊 <b>Выбери тип отчёта:</b>", reply_markup=reports_kb())


# ─── Callback-и ───────────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("report:"))
async def handle_report(callback: CallbackQuery):
    await callback.answer()
    user = callback.from_user
    action = callback.data.split(":", 1)[1]

    # ── Период ─────────────────────────────────────────────
    if action in ("1", "7", "30"):
        days = int(action)
        records = get_transactions(user.id, user.username or user.first_name, days=days)
        text = _build_period_report(records, _period_label(days))
        await callback.message.answer(text)

    # ── По категориям ──────────────────────────────────────
    elif action == "cats":
        records = get_transactions(user.id, user.username or user.first_name)
        text = _build_category_report(records)
        await callback.message.answer(text)

    # ── Графики ────────────────────────────────────────────
    elif action.startswith("chart_"):
        tx_type = "Расход" if "expense" in action else "Доход"
        days = 30
        records = get_transactions(user.id, user.username or user.first_name, days=days)

        if not records:
            await callback.message.answer("📭 Нет данных за последние 30 дней.")
            return

        await callback.message.answer("⏳ Генерирую график…")

        # Круговая по категориям
        pie_buf = pie_chart_by_category(records, tx_type)
        if pie_buf:
            await callback.message.answer_photo(
                BufferedInputFile(pie_buf.read(), filename="pie.png"),
                caption=f"🥧 {tx_type}ы по категориям (30 дней)",
            )

        # Столбчатый по дням
        bar_buf = bar_chart_by_day(records, tx_type)
        if bar_buf:
            await callback.message.answer_photo(
                BufferedInputFile(bar_buf.read(), filename="bar.png"),
                caption=f"📊 {tx_type}ы по дням (30 дней)",
            )

    await callback.message.answer("Что ещё?", reply_markup=main_menu())


# ─── Экспорт CSV ──────────────────────────────────────────────────────────────

@router.message(Command("export"))
@router.message(F.text == "📤 Экспорт CSV")
async def export_csv(message: Message):
    user = message.from_user
    await message.answer("⏳ Формирую файл…")

    csv_data = export_to_csv(user.id, user.username or user.first_name)
    if not csv_data:
        await message.answer("📭 Нет данных для экспорта.")
        return

    file = BufferedInputFile(
        csv_data.encode("utf-8-sig"),  # BOM для Excel
        filename="finance_export.csv",
    )
    await message.answer_document(
        file,
        caption="✅ Экспорт готов! Открой в Excel или Google Sheets.",
    )
