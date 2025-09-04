from telethon import TelegramClient
from conf import api_id, api_hash

# Sessiya nomi, shu nomda fayl yaratiladi
client = TelegramClient('DownloadVideo', api_id, api_hash)

async def main():
    await client.start()  # Telefon raqam so'raydi, keyin Telegram kod kirgizasan
    print("✅ Hisob bog‘landi!")

with client:
    client.loop.run_until_complete(main())
