import asyncio

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardMarkup,
    KeyboardButton,
    FSInputFile
)

import os
TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")

bot = Bot(token=TOKEN)
dp = Dispatcher()

reviews = {}

# Постоянная клавиатура
main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📝 Написать отзыв")]
    ],
    resize_keyboard=True,
    is_persistent=True
)


@dp.message(CommandStart())
async def start(message: Message):
    photo = FSInputFile("welcome.png")

    await message.answer_photo(
        photo=photo,
        caption=(
            "🌟 <b>Добро пожаловать в Secret Отзыв</b>\n\n"
            "Мы ценим мнение каждого клиента.\n\n"
            "📝 Нажмите кнопку ниже и оставьте свой отзыв."
        ),
        parse_mode="HTML",
        reply_markup=main_keyboard
    )


@dp.message(F.text == "📝 Написать отзыв")
async def write_review(message: Message):
    await message.answer(
        "✍️ Напишите ваш отзыв одним сообщением.",
        reply_markup=main_keyboard
    )


@dp.message()
async def review_handler(message: Message):
    if message.text == "📝 Написать отзыв":
        return

    user_id = message.from_user.id

    reviews[user_id] = {
        "review": message.text,
        "name": message.from_user.full_name,
        "username": message.from_user.username
    }

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⭐",
                    callback_data="rate_1"
                ),
                InlineKeyboardButton(
                    text="⭐⭐",
                    callback_data="rate_2"
                ),
                InlineKeyboardButton(
                    text="⭐⭐⭐",
                    callback_data="rate_3"
                )
            ],
            [
                InlineKeyboardButton(
                    text="⭐⭐⭐⭐",
                    callback_data="rate_4"
                ),
                InlineKeyboardButton(
                    text="⭐⭐⭐⭐⭐",
                    callback_data="rate_5"
                )
            ]
        ]
    )

    await message.answer(
        "⭐ Спасибо за отзыв!\n\n"
        "Пожалуйста, поставьте оценку:",
        reply_markup=keyboard
    )


@dp.callback_query(F.data.startswith("rate_"))
async def rating_handler(callback: CallbackQuery):
    user_id = callback.from_user.id

    if user_id not in reviews:
        await callback.answer("Отзыв не найден.")
        return

    rating = int(callback.data.split("_")[1])

    review_data = reviews[user_id]

    review = review_data["review"]
    name = review_data["name"]
    username = review_data["username"]

    stars = "⭐" * rating

    if username:
        author = f"{name} (@{username})"
    else:
        author = name

    channel_message = (
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🌟 <b>НОВЫЙ ОТЗЫВ</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        f"👤 <b>Автор:</b> {author}\n\n"
        f"💬 <b>Отзыв:</b>\n"
        f"{review}\n\n"
        f"⭐ <b>Оценка:</b> {stars}\n\n"
        "━━━━━━━━━━━━━━━━━━━━"
    )

    await bot.send_message(
        chat_id=CHANNEL_ID,
        text=channel_message,
        parse_mode="HTML"
    )

    del reviews[user_id]

    await callback.message.delete()

    await callback.message.answer(
        "✅ Спасибо!\n\n"
        "Ваш отзыв успешно опубликован.\n\n"
        "Если хотите оставить еще один отзыв — нажмите кнопку ниже.",
        reply_markup=main_keyboard
    )

    await callback.answer()


async def main():
    print("Бот успешно запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
