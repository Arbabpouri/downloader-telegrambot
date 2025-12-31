import asyncio
from aiogram import Bot
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer
from aiogram.types.inline_keyboard_markup import InlineKeyboardMarkup
from aiogram.types.inline_keyboard_button import InlineKeyboardButton
from aiogram.enums import ParseMode
from downloaders.youtube import YouTubeDownloader
from settings.logger import setup_logger
from settings.config import BOT_TOKEN
from functions.translator import with_language, with_user_language, _


logger = setup_logger(__name__)


async def _youtube_get_media_info_task(url: str, sender_id: int, lang_code: str | None = None) -> dict | None:
    """
    Get media info from YouTube URL without downloading the media.

    Args:
        url (str): The YouTube URL to extract media info from.
        sender_id (int | str, optional): The ID of the user requesting the info. Defaults to None.
        lang_code (str | None, optional): Language code for translations. Defaults to None.

    Returns:
        dict | None: A dictionary containing media information or None if extraction fails.
    """


    try:

        logger.info(f"Starting youtube_get_media_info_task for URL: {url} and sender_id: {sender_id}")
        
        

        downloader = YouTubeDownloader(url=url)

        with (with_user_language(sender_id) if lang_code is None else with_language(lang=lang_code)):
        
            medias = await downloader.get_media_qualitys()
            if medias:
                print(medias)

            else:
                logger.info(f"No media info found for URL: {url}")
            
    
    except Exception as e:
        logger.exception(e)
    finally:
        

        logger.info(f"Finished youtube_get_media_info_task for URL: {url} and sender_id: {sender_id}")



def youtube_get_media_info_task(url: str, sender_id: int, lang_code: str | None = None) -> dict | None:
    """
    Get media info from YouTube URL without downloading the media.

    Args:
        url (str): The YouTube URL to extract media info from.
        sender_id (int | str, optional): The ID of the user requesting the info. Defaults to None.
        lang_code (str | None, optional): Language code for translations. Defaults to None.

    Returns:
        dict | None: A dictionary containing media information or None if extraction fails.
    """

    loop = asyncio.get_event_loop()
    result = loop.run_until_complete(_youtube_get_media_info_task(url, sender_id, lang_code))
    return result
