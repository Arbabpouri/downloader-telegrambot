import os

from telethon import TelegramClient
from bot.settings.config import API_HASH, API_ID, SESSION_DIR, SESSION_NAME

session_path = os.path.join(SESSION_DIR, SESSION_NAME)

client = TelegramClient(
    session=session_path,
    api_id=API_ID,
    api_hash=API_HASH,
)

client.parse_mode = 'html'
