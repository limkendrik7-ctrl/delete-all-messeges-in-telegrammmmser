import os
import asyncio
import logging
from dotenv import load_dotenv
from telethon import TelegramClient
from telethon.errors import FloodWaitError

# ================= LOGGING =================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler("delete_all.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
log = logging.getLogger(__name__)

# ================= ENV =================
load_dotenv()
API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
PHONE = os.getenv("PHONE")
GROUP = os.getenv("GROUP")

client = TelegramClient("delete_session", API_ID, API_HASH)

# ================= MAIN =================
async def main():
    await client.start(phone=PHONE)
    log.info("🔐 Авторизация успешна")

    chat = await client.get_entity(GROUP)
    log.info(f"🎯 Группа найдена: {GROUP}")

    deleted = 0
    batch = []

    async for msg in client.iter_messages(chat, reverse=False):
        batch.append(msg.id)

        if len(batch) >= 100:
            try:
                await client.delete_messages(chat, batch)
                deleted += len(batch)
                log.info(f"🗑 Удалено сообщений: {deleted}")
                batch.clear()
                await asyncio.sleep(0.5)
            except FloodWaitError as e:
                log.warning(f"⏳ FloodWait {e.seconds} сек")
                await asyncio.sleep(e.seconds)

    # удалить остаток
    if batch:
        await client.delete_messages(chat, batch)
        deleted += len(batch)

    log.info(f"✅ ГОТОВО. Всего удалено сообщений: {deleted}")

with client:
    client.loop.run_until_complete(main())
