# coded with Love by Mohammad Mahdi Arbabpouri
import os
from dotenv import load_dotenv

load_dotenv()


def get_env_int(key, default=None):
    """Get environment variable as integer with better error handling"""
    value = os.getenv(key)
    if value is None or value == "":
        if default is not None:
            return default
        raise ValueError(
            f"Required environment variable '{key}' is not set or empty")
    try:
        return int(value)
    except ValueError:
        raise ValueError(
            f"Environment variable '{key}' must be a valid integer, got: '{value}'"
        )


def get_env_str(key, default=None):
    """Get environment variable as string with better error handling"""
    value = os.getenv(key, default)
    if value is None or (value == "" and default is None):
        raise ValueError(
            f"Required environment variable '{key}' is not set or empty")
    return value


SESSION_NAME = get_env_str('SESSION_NAME', 'Downloader')
SESSION_DIR = get_env_str('SESSION_DIR', '.')
API_ID = get_env_int('API_ID')
API_HASH = get_env_str('API_HASH')
BOT_TOKEN = get_env_str('BOT_TOKEN')
BOT_USERNAME = get_env_str('BOT_USERNAME')  # Without @, example: BaseDownloader_TelegramBot
BOT_NAME = get_env_str('BOT_NAME', "Mega Downloader")
REDIS_HOST = get_env_str('REDIS_HOST', '127.0.0.1')
REDIS_PORT = get_env_int('REDIS_PORT', 6379)
REDIS_DB = get_env_int('REDIS_DB', 0)
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD")
REDIS_PASSWORD = REDIS_PASSWORD if REDIS_PASSWORD != "" else None
DEFAULT_ADMINS_USER_ID = {
    int(admin_id)
    for admin_id in os.getenv("DEFAULT_ADMINS_USER_ID", "").split(",")
    if admin_id.strip()
}
CREATOR_USER_ID = get_env_int('CREATOR_USER_ID', 2056493966)
SUPPORT_USERNAME = get_env_str('SUPPORT_USERNAME', "")  # without @, example Jarrae
MEDIAS_FOLDER = r"/tmp"
MEDIA_CHANNEL = get_env_int('MEDIA_CHANNEL')
DELETE_MEDIA_TIME_LIMIT = get_env_int('DELETE_MEDIA_TIME_LIMIT', 60)  # in seconds, default 60 seconds
DEFAULT_TELEGRAM_API_URL = 'https://api.telegram.org'
TELEGRAM_API_URL = get_env_str('TELEGRAM_API_URL', DEFAULT_TELEGRAM_API_URL)
TELEGRAM_API_URL_IS_LOCAL = False if TELEGRAM_API_URL == DEFAULT_TELEGRAM_API_URL else True
QUEUE_NAME = get_env_str('QUEUE_NAME', 'downloads_tasks')
CHAT_ID_FOR_LOG = get_env_int('CHAT_ID_FOR_LOG', list(DEFAULT_ADMINS_USER_ID)[0])
DEFAULT_LANGUAGE = get_env_str("DEFAULT_LANGUAGE", "en")
