import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="telethon")

import signal
import asyncio
import logging
import sys
from os import getenv

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from telethon import TelegramClient, events
from mainfunctions import location, router, round_play, stop
from conf import TOKEN, bot_id, api_id, api_hash
from stream import start_stream, stop_stream, is_streaming

bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()
dp.include_router(router)

client = TelegramClient("DownloadVideo", api_id, api_hash)

@client.on(events.NewMessage(from_users=bot_id))
async def video_downloader(event: events.NewMessage.Event):
    if event.video:  # faqat video bo'lsa
        try:
            file_path = await event.download_media(file=location)
            await bot.send_message(1646156296, f"📥 Video yuklab olindi: {file_path}")
        except Exception as e:
            await bot.send_message(1646156296, f"Xato: {e}")
    else:
        print("❌ Video emas, o'tkazib yuborildi")

async def shutdown(loop):
    global stop
    print("↪ To‘xtatilmoqda...")
    # ffmpeg oqimini to‘xtatamiz
    if is_streaming():
        stop = True
        await stop_stream()

    # Telethon yopamiz
    await client.disconnect()
    # Botni yopamiz
    await bot.session.close()

    # Barcha tasklarni bekor qilamiz
    tasks = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
    [task.cancel() for task in tasks]
    await asyncio.gather(*tasks, return_exceptions=True)
    loop.stop()

async def main():
    loop = asyncio.get_running_loop()
    loop.add_signal_handler(signal.SIGINT, lambda: asyncio.create_task(shutdown(loop)))
    loop.add_signal_handler(signal.SIGTERM, lambda: asyncio.create_task(shutdown(loop)))

    # oqimni fon taskda ishga tushiramiz
    asyncio.create_task(round_play())

    await client.start()
    aiogram_task = asyncio.create_task(dp.start_polling(bot))
    telethon_task = asyncio.create_task(client.run_until_disconnected())
    await asyncio.gather(aiogram_task, telethon_task)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())
