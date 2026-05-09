"""
FSM-состояния для диалога добавления транзакции.
"""
from aiogram.fsm.state import State, StatesGroup


class TransactionFSM(StatesGroup):
    """Шаги диалога добавления транзакции."""
    choosing_type = State()       # Расход / Доход
    choosing_category = State()   # Категория
    entering_description = State()  # Описание
    entering_amount = State()     # Сумма
    choosing_payment = State()    # Способ оплаты
    entering_comment = State()    # Комментарий (опционально)
    confirming = State()          # Подтверждение
