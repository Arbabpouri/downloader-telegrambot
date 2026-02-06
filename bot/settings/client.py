from telethon import TelegramClient
from bot.settings.config import API_HASH, API_ID, SESSION_NAME


client = TelegramClient(
    session=SESSION_NAME,
    api_id=API_ID,
    api_hash=API_HASH,
)

client.parse_mode = 'html'
