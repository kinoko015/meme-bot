import asyncio
import random
import sqlite3
from datetime import datetime
import logging

from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.default import DefaultBotProperties

# Настройка логирования (чтобы видеть, что происходит)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = "9187692094:AAExp-I_p96l__ur5U-k1qxoILxSn9Ff3r4"
OWNER_ID = 911446628
GROUP_ID = -1005957833742

# --- НАСТРОЙКИ ПРОКСИ / VPN ---
# Если не работает без VPN, раскомментируй строку ниже и вставь свой прокси из VPN-клиента
# proxy = "socks5://127.0.0.1:1080"  # Пример для Shadowsocks/V2Ray
proxy = None

# Создаем сессию с прокси (если он есть)
if proxy:
    session = AiohttpSession(proxy=proxy)
    bot = Bot(token=TOKEN, session=session, default=DefaultBotProperties(parse_mode="HTML"))
else:
    bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode="HTML"))

dp = Dispatcher()

# Как часто бот пишет сам (в минутах)
MIN_MINUTES = 60
MAX_MINUTES = 360

# Тихие часы: с 23:00 до 9:00 бот молчит
QUIET_FROM = 23
QUIET_TO = 9

CAPTIONS = [
    "Это она хотела написать ты чмо и описалась",
    "Ты туда сюда там катаешься чтоле",
    "Веду афанасьева на пары",
    "Я думала это какой-то предмет у нас новый",
    "В каком году рональдо выиграл фифу в лиге чемпионов",
    "Начало: я сижу пью... Конец:",
]

db = sqlite3.connect("photos.db")
db.execute(
    "CREATE TABLE IF NOT EXISTS photos ("
    "id INTEGER PRIMARY KEY AUTOINCREMENT, "
    "chat_id INTEGER, "
    "file_id TEXT UNIQUE)"
)
db.commit()

def save(chat_id, file_id):
    db.execute(
        "INSERT OR IGNORE INTO photos (chat_id, file_id) VALUES (?, ?)",
        (chat_id, file_id),
    )
    db.commit()

def is_quiet_time():
    hour = datetime.now().hour
    return hour >= QUIET_FROM or hour < QUIET_TO

# --- ХЭНДЛЕРЫ ---

@dp.message(Command("id"))
async def show_id(message: types.Message):
    await message.answer(
        f"id чата: {message.chat.id}\nтвой id: {message.from_user.id}"
    )

@dp.message(F.photo, F.chat.type == "private")
async def photo_from_owner(message: types.Message):
    if message.from_user.id != OWNER_ID:
        return
    save(GROUP_ID, message.photo[-1].file_id)
    await message.answer("Добавила в коллекцию ✅")

#@dp.message(F.photo, F.chat.type.in_({"group", "supergroup"}))
#async def photo_from_group(message: types.Message):
   # save(message.chat.id, message.photo[-1].file_id)

# --- ФОНОВАЯ ЗАДАЧА ---

async def random_poster():
    while True:
        await asyncio.sleep(random.randint(MIN_MINUTES, MAX_MINUTES) * 60)

        if is_quiet_time():
            continue

        row = db.execute(
            "SELECT file_id FROM photos WHERE chat_id = ? ORDER BY RANDOM() LIMIT 1",
            (GROUP_ID,),
        ).fetchone()
        if row:
            try:
                await bot.send_photo(GROUP_ID, row[0], caption=random.choice(CAPTIONS))
                logger.info("Отправлено фото в группу.")
            except Exception as e:
                logger.error(f"Ошибка при отправке фото: {e}")

# --- ЗАПУСК ---

async def main():
    logger.info("Бот запускается...")
    asyncio.create_task(random_poster())
    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Критическая ошибка при запуске polling: {e}")

if __name__ == "__main__":
    asyncio.run(main())