import os
import asyncio
import datetime

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram import types
from aiogram.enums import ParseMode

from dotenv import load_dotenv, find_dotenv

from parcer import collect_new_orders  # Импорт из scraper.py

load_dotenv(find_dotenv())

bot = Bot(token=os.getenv('TOKEN'))
dp = Dispatcher()

storage_file = 'last_seen_links.txt'
CHAT_ID = os.getenv('CHAT_ID')

@dp.message(CommandStart())
async def start_cmd(message: types.Message):
    await message.answer(f'Привет! Твой chat ID: {message.chat.id}')

# Читаем последние отправленные ссылки (можно использовать published или href)
def load_last_links():
    if os.path.exists(storage_file):
        with open(storage_file, 'r') as f:
            return set(line.strip() for line in f)
    return set()

def save_last_links(links):
    with open(storage_file, 'a') as f:
        for link in links:
            f.write(link + '\n')

async def monitor_orders():
    while True:
        try:
            seen_links = load_last_links()
            orders = collect_new_orders()

            new_orders = [o for o in orders if o['href'] not in seen_links]

            for order in new_orders:
                msg = (
                    f"<b>📌 Название:</b> <i>{order['title']}</i>\n\n"
                    f"<b>📝 Описание:</b>\n{order['description']}\n\n"
                    f"🔗 <a href='{order['href']}'>Перейти по ссылке</a>"
                )
                await bot.send_message(CHAT_ID, msg, parse_mode=ParseMode.HTML)

            if new_orders:
                save_last_links([o['href'] for o in new_orders])

        except Exception as e:
            print('Ошибка в мониторинге:', e)

        await asyncio.sleep(180)

async def main():
    asyncio.create_task(monitor_orders())
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
