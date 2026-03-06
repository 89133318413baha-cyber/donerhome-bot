from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from app.database import add_user, remove_user

router = Router()

main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📋 Меню"), KeyboardButton(text="🛒 Мои заказы")],
        [KeyboardButton(text="🔔 Подписаться"), KeyboardButton(text="🔕 Отписаться")],
        [KeyboardButton(text="ℹ️ О нас")],
    ],
    resize_keyboard=True,
)


@router.message(CommandStart())
async def cmd_start(message: Message):
    await add_user(message.chat.id, message.from_user.username, message.from_user.first_name)
    await message.answer(
        f"Привет, {message.from_user.first_name}! 👋\n\n"
        "Я бот <b>DonerHome</b> — буду отправлять тебе уведомления "
        "о статусе заказов, акциях и специальных предложениях.\n\n"
        "Ты уже подписан на уведомления!",
        parse_mode="HTML",
        reply_markup=main_keyboard,
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "<b>Доступные команды:</b>\n\n"
        "/start — Запустить бота\n"
        "/help — Помощь\n"
        "/subscribe — Подписаться на уведомления\n"
        "/unsubscribe — Отписаться от уведомлений\n"
        "/status — Проверить статус подписки",
        parse_mode="HTML",
    )


@router.message(Command("subscribe"))
@router.message(F.text == "🔔 Подписаться")
async def cmd_subscribe(message: Message):
    await add_user(message.chat.id, message.from_user.username, message.from_user.first_name)
    await message.answer("✅ Ты подписан на уведомления!")


@router.message(Command("unsubscribe"))
@router.message(F.text == "🔕 Отписаться")
async def cmd_unsubscribe(message: Message):
    await remove_user(message.chat.id)
    await message.answer(
        "🔕 Ты отписался от уведомлений.\n"
        "Используй /subscribe чтобы подписаться снова."
    )


@router.message(F.text == "📋 Меню")
async def show_menu(message: Message):
    await message.answer(
        "🍖 <b>Наше меню:</b>\n\n"
        "1. Донер классический — 350₽\n"
        "2. Донер острый — 380₽\n"
        "3. Донер с сыром — 400₽\n"
        "4. Донер XXL — 500₽\n"
        "5. Картошка фри — 150₽\n"
        "6. Напитки — от 100₽\n\n"
        "Для заказа используйте наше приложение!",
        parse_mode="HTML",
    )


@router.message(F.text == "ℹ️ О нас")
async def about(message: Message):
    await message.answer(
        "🏠 <b>DonerHome</b> — доставка вкуснейших донеров!\n\n"
        "📞 Телефон: +7 (999) 123-45-67\n"
        "⏰ Работаем: 10:00 — 23:00\n"
        "📍 Доставка по всему городу",
        parse_mode="HTML",
    )
