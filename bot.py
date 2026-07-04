import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

TOKEN = "8906089330:AAGIKfh_LwfYP-wl-L7YXUKEUY1ww78C9GA"
ADMIN_ID = 1021659065

bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())

CATEGORIES = [
    "🏍 Мотоцикли ендуро",
    "🛣 Мотоцикли дорожні",
    "🗺 Мотоцикли турист",
    "⚡ Електро скутери",
    "⚡ Електро велосипеди",
    "🛵 Бензинові скутери",
    "🚜 Трактори",
    "🛺 Трицикли",
]

class Order(StatesGroup):
    waiting_brand = State()
    waiting_budget = State()

def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏍 Техніка", callback_data="menu_tech")],
        [InlineKeyboardButton(text="📍 Адреса", callback_data="menu_address"),
         InlineKeyboardButton(text="🕐 Графік роботи", callback_data="menu_hours")],
        [InlineKeyboardButton(text="📞 Менеджер", callback_data="menu_manager")],
    ])

def tech_menu() -> InlineKeyboardMarkup:
    buttons = []
    for cat in CATEGORIES:
        buttons.append([InlineKeyboardButton(text=cat, callback_data=f"cat_{cat}")])
    buttons.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="back_main")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def back_main() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏠 Головне меню", callback_data="back_main")]
    ])

@dp.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Привіт! Вітаємо в магазині Модуль 👋\n"
        "Ми знаходимось у Сарнах і раді допомогти з вибором товару.\n\n"
        "Оберіть що вас цікавить:",
        reply_markup=main_menu()
    )

@dp.callback_query(F.data == "back_main")
async def back_to_main(call: CallbackQuery, state: FSMContext):
    await state.clear()
    await call.message.edit_text(
        "Привіт! Вітаємо в магазині Модуль 👋\n"
        "Ми знаходимось у Сарнах і раді допомогти з вибором товару.\n\n"
        "Оберіть що вас цікавить:",
        reply_markup=main_menu()
    )

@dp.callback_query(F.data == "menu_tech")
async def show_tech(call: CallbackQuery):
    await call.message.edit_text(
        "🏍 Оберіть категорію техніки:",
        reply_markup=tech_menu()
    )

@dp.callback_query(F.data == "menu_address")
async def show_address(call: CallbackQuery):
    await call.message.edit_text(
        "📍 Наша адреса:\n"
        "Рівненська область, м. Сарни, Європейська 27Є\n\n"
        "📌 Орієнтир: центр міста",
        reply_markup=back_main()
    )

@dp.callback_query(F.data == "menu_hours")
async def show_hours(call: CallbackQuery):
    await call.message.edit_text(
        "🕐 Графік роботи:\n\n"
        "Пн–Пт: 8:00 – 18:00\n"
        "Субота: 8:00 – 16:00\n"
        "Неділя: 8:00 – 15:00\n\n"
        "Чекаємо на Вас 🤗",
        reply_markup=back_main()
    )

@dp.callback_query(F.data == "menu_manager")
async def show_manager(call: CallbackQuery):
    await call.message.edit_text(
        "📞 Зв'язок з менеджером:\n\n"
        "📱 093 468 49 78\n"
        "📱 095 215 13 33\n"
        "📱 050 981 68 71\n\n"
        "Також пишіть у Viber / Telegram\n"
        "Завжди раді 🤝",
        reply_markup=back_main()
    )

@dp.callback_query(F.data.startswith("cat_"))
async def category_selected(call: CallbackQuery, state: FSMContext):
    category = call.data.replace("cat_", "")
    await state.update_data(category=category)
    await state.set_state(Order.waiting_brand)
    await call.message.edit_text(
        f"Ви обрали: {category}\n\n"
        "1️⃣ Яку марку та модель розглядаєте?\n"
        "(Напишіть або напишіть 'не знаю' якщо ще не визначились)"
    )

@dp.message(Order.waiting_brand)
async def get_brand(message: Message, state: FSMContext):
    await state.update_data(brand=message.text)
    await state.set_state(Order.waiting_budget)
    await message.answer("2️⃣ Який бюджет плануєте?\n(наприклад: до 30 000 грн)")

@dp.message(Order.waiting_budget)
async def get_budget(message: Message, state: FSMContext):
    data = await state.get_data()
    await state.clear()

    category = data.get("category")
    brand = data.get("brand")
    budget = message.text
    user = message.from_user
    username = f"@{user.username}" if user.username else "немає username"

    await bot.send_message(
        ADMIN_ID,
        f"🔔 Нова заявка!\n\n"
        f"👤 Клієнт: {user.full_name} ({username})\n"
        f"🆔 ID: {user.id}\n\n"
        f"📦 Категорія: {category}\n"
        f"🏷 Марка/модель: {brand}\n"
        f"💰 Бюджет: {budget}"
    )

    await message.answer(
        "✅ Дякуємо! Ваша заявка прийнята.\n"
        "Менеджер зв'яжеться з вами найближчим часом 🤝",
        reply_markup=back_main()
    )

async def main():
    logging.basicConfig(level=logging.INFO)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
