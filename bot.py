import asyncio

from datetime import datetime

users = {}

from aiogram import Bot, Dispatcher, F
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    Message,
    FSInputFile,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery
)

TOKEN = "8091886746:AAGXXZz8VsPxxkJPRSPfKDucV0YJlSgMnzA"
ADMIN_ID = 8042425313

bot = Bot(TOKEN, parse_mode=ParseMode.HTML)
dp = Dispatcher(storage=MemoryStorage())

# Память бота

# users = {
#     user_id: {
#         "username": "name",
#         "premium": False,
#         "made": 0,
#         "reg_date": "01.01.2026"
#     }
# }

# Клавиатуры
menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🏌️‍♀️ Free Watermark")],
        [KeyboardButton(text="🔥 Premium Watermark")],
        [KeyboardButton(text="👤 Профиль")]
    ],
    resize_keyboard=True
)

free_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="1️⃣ Первый вариант", callback_data="free1")],
        [InlineKeyboardButton(text="2️⃣ Второй вариант", callback_data="free2")]
    ]
)

premium_buy = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="✅ Я оплатил", callback_data="paid")]
    ]
)

premium_select = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="1️⃣ Вариант", callback_data="prem1")],
        [InlineKeyboardButton(text="2️⃣ Вариант", callback_data="prem2")]
    ]
)

# Состояния
class FreeState(StatesGroup):
    nick = State()

class PremiumState(StatesGroup):
    nick = State()

# Функции

def add_user(user_id, username):
    if user_id not in users:
        users[user_id] = {
            "username": username,
            "premium": False,
            "made": 0,
            "reg_date": datetime.now().strftime("%d.%m.%Y")
        }


def get_user(user_id):
    return users[user_id]


def set_premium(user_id):
    users[user_id]["premium"] = True

# START
@dp.message(CommandStart())
async def start(message: Message):
    add_user(message.from_user.id, message.from_user.username)

    await message.answer(
        f"""
👋 Добро пожаловать, @{message.from_user.username}

Тут ты можешь приобрести Watermark
или Premium Watermark 🔥
""",
        reply_markup=menu
    )

# ПРОФИЛЬ
@dp.message(F.text == "👤 Профиль")
async def profile(message: Message):
    user = get_user(message.from_user.id)

    sub = "Premium" if user["premium"] else "Free"
    old = "🔥 Вы олд брат" if user["made"] >= 5 else "🌱 Вы новичок"

    await message.answer(
        f"""
👤 Ваш профиль

🎬 Сделано ватермарк: {user['made']}
💎 Подписка: {sub}
📅 Вы тут с: {user['reg_date']}

{old}
"""
    )

# FREE
@dp.message(F.text == "🏌️‍♀️ Free Watermark")
async def free(message: Message):
    await message.answer(

        "Выбери вариант 👇",
        reply_markup=free_kb
    )

@dp.callback_query(F.data.in_(["free1", "free2"]))
async def free_select(callback: CallbackQuery, state: FSMContext):
    await state.update_data(variant=callback.data)

    await callback.message.answer(
        "✍️ Напиши ник который вставить в Watermark"
    )

    await state.set_state(FreeState.nick)

@dp.message(FreeState.nick)
async def free_nick(message: Message, state: FSMContext):
    data = await state.get_data()
    variant = data["variant"]

    await message.answer(
        "⏳ Отлично ваша заявка рассматривается 10-15 минут"
    )

    await bot.send_message(
        ADMIN_ID,
        FSInputFile(photo),
        caption=f"""
📥 Новый заказ

👤 Пользователь: @{message.from_user.username}
🆔 ID: {message.from_user.id}

📦 Подписка: Free
🎨 Вариант: {variant}
✍️ Ник: {message.text}
"""
    )

    await state.clear()

# PREMIUM
@dp.message(F.text == "🔥 Premium Watermark")
async def premium(message: Message):
    user = get_user(message.from_user.id)

    if not user["premium"]
        await message.answer(
            """
🔥 Premium Watermark

Чтобы пользоваться Premium
оплати 15₽ 👇

💳 2200 3803 0239 4937
🏦 Россельхозбанк
""",
            reply_markup=premium_buy
        )

    else:
        await message.answer(

            "Выбери Premium вариант 👇",
            reply_markup=premium_select
        )

@dp.callback_query(F.data == "paid")
async def paid(callback: CallbackQuery):
    await callback.message.answer(
        "⏳ Ваша оплата рассматривается админом"
    )

    await bot.send_message(
        ADMIN_ID,
        f"""
📥 Новый заказ Premium

👤 @{callback.from_user.username}
🆔 ID: {callback.from_user.id}

Проверь оплату.
"""
    )

@dp.callback_query(F.data.in_(["prem1", "prem2"]))
async def prem_select(callback: CallbackQuery, state: FSMContext):
    await state.update_data(variant=callback.data)

    await callback.message.answer(
        "✍️ Напиши ник который вставить в Watermark"
    )

    await state.set_state(PremiumState.nick)

@dp.message(PremiumState.nick)
async def prem_nick(message: Message, state: FSMContext):
    data = await state.get_data()
    variant = data["variant"]

    await message.answer(
        "⏳ Заявка отправлена админу"
    )

    await bot.send_message(
        ADMIN_ID,
        FSInputFile(photo),
        caption=f"""
📥 Новый Premium заказ

👤 @{message.from_user.username}
🆔 ID: {message.from_user.id}

💎 Подписка: Premium
🎨 Вариант: {variant}
✍️ Ник: {message.text}
"""
    )

    await state.clear()

# ЗАПУСК
async def main():
    await dp.start_polling(bot)

asyncio.run(main())