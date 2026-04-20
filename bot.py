import asyncio

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove
)

import db


# =========================
# 🔑 ТОКЕН
# =========================
TOKEN = "8600081393:AAGAouUbw6m80ISQKiNaJt85xGCGqhpvhIM"

bot = Bot(token=TOKEN)
dp = Dispatcher()


# =========================
# 🧠 СОСТОЯНИЯ
# =========================
class Form(StatesGroup):
    gender = State()
    age = State()


# =========================
# ⌨️ КЛАВИАТУРЫ
# =========================

gender_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Мужской"), KeyboardButton(text="Женский")]
    ],
    resize_keyboard=True,
    one_time_keyboard=True
)

menu_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Мой профиль")],
        [KeyboardButton(text="Настройки")]
    ],
    resize_keyboard=True
)

profile_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Изменить данные")],
        [KeyboardButton(text="Назад")]
    ],
    resize_keyboard=True
)


# =========================
# 🚀 START
# =========================
@dp.message(Command("start"))
async def start(message: types.Message, state: FSMContext):
    user = db.get_user(message.from_user.id)

    if user:
        await message.answer("Главное меню:", reply_markup=menu_kb)
        return

    await message.answer("Выберите ваш пол:", reply_markup=gender_kb)
    await state.set_state(Form.gender)


# =========================
# 👤 ПОЛ
# =========================
@dp.message(Form.gender)
async def process_gender(message: types.Message, state: FSMContext):
    if message.text not in ["Мужской", "Женский"]:
        await message.answer("Используй кнопки 👇")
        return

    await state.update_data(gender=message.text)

    await message.answer(
        "Введите возраст (10–90):",
        reply_markup=ReplyKeyboardRemove()
    )

    await state.set_state(Form.age)


# =========================
# 🎂 ВОЗРАСТ
# =========================
@dp.message(Form.age)
async def process_age(message: types.Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Возраст должен быть числом!")
        return

    age = int(message.text)

    if age < 10 or age > 90:
        await message.answer("Возраст должен быть от 10 до 90!")
        return

    data = await state.get_data()
    user_id = message.from_user.id

    db.add_user(user_id, data["gender"], age)

    await message.answer("✅ Регистрация завершена!")
    await message.answer("Главное меню:", reply_markup=menu_kb)

    await state.clear()


# =========================
# 👤 ПРОФИЛЬ (ФИКС)
# =========================
@dp.message(lambda message: message.text and "профиль" in message.text.lower())
async def profile(message: types.Message):
    user = db.get_user(message.from_user.id)

    if not user:
        await message.answer("Сначала зарегистрируйся через /start")
        return

    gender, age, rating = user

    await message.answer(
        f"👤 Профиль:\n"
        f"Пол: {gender}\n"
        f"Возраст: {age}\n"
        f"⭐ Рейтинг: {rating}",
        reply_markup=profile_kb
    )


# =========================
# 🔧 ИЗМЕНЕНИЕ ДАННЫХ
# =========================
@dp.message(lambda message: message.text == "Изменить данные")
async def edit(message: types.Message, state: FSMContext):
    await message.answer("Выберите новый пол:", reply_markup=gender_kb)
    await state.set_state(Form.gender)


# =========================
# 🔙 НАЗАД
# =========================
@dp.message(lambda message: message.text == "Назад")
async def back(message: types.Message):
    await message.answer("Главное меню:", reply_markup=menu_kb)


# =========================
# ⚙️ НАСТРОЙКИ
# =========================
@dp.message(lambda message: message.text == "Настройки")
async def settings(message: types.Message):
    await message.answer("⚙️ Настройки пока пустые")


# =========================
# ▶️ ЗАПУСК
# =========================
async def main():
    db.init_db()
    print("Bot is running...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())