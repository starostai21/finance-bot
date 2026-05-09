# 💰 Finance Tracker Bot

Telegram-бот для учёта личных финансов. Записывает расходы и доходы в Google Sheets, строит графики и отчёты.

---

## 🚀 Быстрый старт

### 1. Создай Telegram-бота

1. Открой [@BotFather](https://t.me/BotFather) в Telegram
2. Отправь `/newbot`
3. Придумай имя и username бота
4. Скопируй **токен** (вида `1234567890:ABCDef...`)

---

### 2. Настрой Google Sheets

#### 2.1 Создай сервисный аккаунт

1. Перейди на [console.cloud.google.com](https://console.cloud.google.com)
2. Создай новый проект (или выбери существующий)
3. В меню слева: **APIs & Services → Library**
4. Найди и включи:
   - **Google Sheets API**
   - **Google Drive API**
5. Перейди в **APIs & Services → Credentials**
6. Нажми **Create Credentials → Service Account**
7. Заполни имя, нажми **Done**
8. Нажми на созданный аккаунт → вкладка **Keys**
9. **Add Key → Create new key → JSON**
10. Скачается файл `credentials.json` — положи его в папку бота

#### 2.2 Создай таблицу

1. Открой [Google Sheets](https://sheets.google.com)
2. Создай новую таблицу
3. Скопируй ID из URL:
   ```
   https://docs.google.com/spreadsheets/d/ЭТО_И_ЕСТЬ_ID/edit
   ```
4. Открой файл `credentials.json`, найди поле `client_email`
5. В таблице: **Поделиться** → вставь этот email → **Редактор**

---

### 3. Установи зависимости

```bash
# Создай виртуальное окружение (рекомендуется)
python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows

# Установи пакеты
pip install -r requirements.txt
```

---

### 4. Настрой переменные окружения

```bash
cp .env.example .env
```

Открой `.env` и заполни:

```env
BOT_TOKEN=твой_токен_от_BotFather
GOOGLE_CREDENTIALS_FILE=credentials.json
GOOGLE_SPREADSHEET_ID=id_твоей_таблицы
```

---

### 5. Запусти бота

```bash
python bot.py
```

---

## 📁 Структура проекта

```
finance_bot/
├── bot.py                  # Точка входа
├── config.py               # Настройки и константы
├── requirements.txt        # Зависимости
├── .env                    # Переменные окружения (не коммить!)
├── credentials.json        # Google API ключ (не коммить!)
│
├── handlers/
│   ├── start.py            # /start, /help
│   ├── add_transaction.py  # FSM-диалог добавления транзакции
│   ├── reports.py          # Отчёты и экспорт CSV
│   └── history.py          # История операций
│
├── keyboards/
│   └── keyboards.py        # Все клавиатуры и кнопки
│
├── utils/
│   ├── states.py           # FSM-состояния
│   └── sheets.py           # Работа с Google Sheets
│
└── reports/
    └── charts.py           # Генерация графиков
```

---

## 🤖 Команды бота

| Команда | Описание |
|---------|----------|
| `/start` | Главное меню |
| `/add` | Добавить транзакцию |
| `/report` | Отчёты и статистика |
| `/history` | История операций |
| `/export` | Экспорт в CSV |
| `/help` | Справка |

---

## 📊 Структура данных в Google Sheets

Каждый пользователь получает **отдельный лист** с именем `userID_username`.

| Колонка | Описание |
|---------|----------|
| Дата | DD.MM.YYYY HH:MM |
| Тип | Расход / Доход |
| Категория | Еда, Транспорт, Зарплата… |
| Описание | Текст от пользователя |
| Сумма | Отрицательная для расходов |
| Способ оплаты | Карта, Наличные… |
| Комментарий | Необязательный текст |
| Пользователь | Username |
| User ID | Telegram ID |

---

## ⚙️ Кастомизация

### Добавить категорию

В `config.py` добавь в список `EXPENSE_CATEGORIES` или `INCOME_CATEGORIES`:

```python
EXPENSE_CATEGORIES = [
    "🍔 Еда",
    "🐕 Ветеринар",  # ← новая категория
    ...
]
```

### Добавить способ оплаты

```python
PAYMENT_METHODS = [
    "💳 Карта",
    "🏦 Счёт", # ← новый способ
    ...
]
```

---

## 🔒 Безопасность

- Никогда не коммить `.env` и `credentials.json` в Git
- Добавь их в `.gitignore`:
  ```
  .env
  credentials.json
  ```

---

## 🐛 Частые проблемы

**Ошибка `gspread.exceptions.SpreadsheetNotFound`**
→ Убедись, что ты поделился таблицей с email сервисного аккаунта.

**Ошибка `GOOGLE_CREDENTIALS_FILE not found`**
→ Убедись, что `credentials.json` лежит в папке бота.

**Бот не отвечает**
→ Проверь токен в `.env`. Убедись, что бот запущен (`python bot.py`).
