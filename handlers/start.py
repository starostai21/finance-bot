"""
Обработчик команды /start и главного меню.
"""
from aiogram import Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message

from keyboards.keyboards import main_menu

router = Router()

WELCOME_TEXT = """
👋 <b>Привет, {name}!</b>

Я — бот для учёта личных финансов 💰

<b>Что я умею:</b>
➕ Записывать расходы и доходы
📊 Строить отчёты по периодам
📈 Показывать графики
📤 Экспортировать данные в CSV

<b>Каждая транзакция включает:</b>
• Дату и время
• Тип (расход/доход)
• Категорию
• Описание и комментарий
• Сумму и способ оплаты

Выбери действие в меню ниже 👇
"""

HELP_TEXT = """
<b>📖 Справка по командам:</b>

/start — главное меню
/add — добавить транзакцию
/report — отчёты и статистика
/history — история операций
/export — экспорт в CSV
/help — эта справка

<b>Как добавить транзакцию:</b>
1️⃣ Нажми «➕ Добавить транзакцию»
2️⃣ Выбери тип: расход или доход
3️⃣ Выбери категорию из списка
4️⃣ Введи описание текстом
5️⃣ Введи сумму числом
6️⃣ Выбери способ оплаты
7️⃣ Добавь комментарий (или пропусти)
8️⃣ Подтверди сохранение ✅
"""


@router.message(CommandStart())
async def cmd_start(message: Message):
    name = message.from_user.first_name or "друг"
    await message.answer(
        WELCOME_TEXT.format(name=name),
        reply_markup=main_menu(),
    )


@router.message(Command("help"))
@router.message(lambda m: m.text == "ℹ️ Помощь")
async def cmd_help(message: Message):
    await message.answer(HELP_TEXT, reply_markup=main_menu())
