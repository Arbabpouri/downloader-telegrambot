import asyncio
from datetime import datetime
from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer
from aiogram.types.inline_keyboard_markup import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.enums import ParseMode
from bot.downloaders.youtube import YouTubeDownloader, YouTubeVideoFormat
from bot.buttons.inline_buttons import InlineButtonsData
from bot.settings.logger import setup_logger
from bot.settings.config import BOT_TOKEN, TELEGRAM_API_URL, BOT_USERNAME, CHAT_ID_FOR_LOG
from bot.functions.translator import with_language, with_user_language, _
from bot.utils.exceptions import SessionExpiredError

logger = setup_logger(__name__)


def select_quality_keyboard(formats_list: list[YouTubeVideoFormat]) -> InlineKeyboardMarkup:
    """
    Create an inline keyboard for selecting video quality.
    Args:
        formats_list (list[str]): A list of available video formats.
    Returns:
        InlineKeyboardMarkup: An inline keyboard markup with format options.
    """

    keyboard = InlineKeyboardBuilder()
    for item in formats_list:
        logger.debug(f"Available format: {item}")
        size_mb = (
            f"{item.filesize / 1024 / 1024:.2f}"
            if item.filesize is not None
            else "?"
        )

        keyboard.button(
            text=f"{item.quality if item.quality else '?'}p · {size_mb}MB",
            callback_data=InlineButtonsData.select_quality(item.format_id).decode()
        )
    
    keyboard.adjust(2)
    return keyboard.as_markup()


async def _youtube_get_media_info_task(url: str, chat_id: int, sender_id: int, wait_message_id: int, reply_to_message_id: int ,lang_code: str | None = None) -> dict | None:
    """
    Get media info from YouTube URL without downloading the media.

    Args:
        url (str): The YouTube URL to extract media info from.
        chat_id (int): The ID of the chat requesting the info.
        sender_id (int): The ID of the user requesting the info.
        wait_message_id (int): The ID of the wait message.
        reply_to_message_id (int): The ID of the url message
        lang_code (str | None, optional): Language code for translations. Defaults to None.

    Returns:
        dict | None: A dictionary containing media information or None if extraction fails.
    """

    try:

        logger.info(f"Starting youtube_get_media_info_task for URL: {url} and sender_id: {sender_id}")
        downloader = None
        bot = None
        tg_session = AiohttpSession(api=TelegramAPIServer.from_base(TELEGRAM_API_URL))
        bot = Bot(token=BOT_TOKEN, session=tg_session, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
        
        downloader = YouTubeDownloader(url=url)

        with (with_user_language(sender_id) if lang_code is None else with_language(lang=lang_code)):
        
            medias = await downloader.get_media_qualitys()
            if medias:

                caption = _("MEDIA_INFO_LIST").format(
                    title=medias.title,
                    description=medias.description[:200] if medias.description else "",
                    upload_date=datetime.strptime(medias.upload_date, '%Y%m%d').strftime('%Y/%m/%d') if medias.upload_date else "",
                    duration=medias.duration,
                    view_count=f"{medias.view_count:,}" if medias.view_count else "",
                    like_count=f"{medias.like_count:,}" if medias.like_count else "",
                    comment_count=f"{medias.comment_count:,}" if medias.comment_count else "",
                    channel_url=medias.channel_url.unicode_string() if medias.channel_url else "",
                    bot_link=f"t.me/{BOT_USERNAME}"
                )

                buttons = select_quality_keyboard(formats_list=medias.formats)
                if medias.thumbnail:
                    await bot.send_photo(
                        chat_id=chat_id,
                        photo=medias.thumbnail.unicode_string(),
                        caption=caption,
                        reply_markup=buttons,
                        reply_to_message_id=reply_to_message_id
                    )
                else:
                    await bot.send_message(
                        chat_id=chat_id,
                        text=caption,
                        reply_markup=buttons,
                        reply_to_message_id=reply_to_message_id
                    )


            else:
                await bot.send_message(chat_id=chat_id, text=_("MEDIA_NOT_FOUND"), reply_to_message_id=reply_to_message_id)
                logger.info(f"No media info found for URL: {url}")
    
    except SessionExpiredError as e:
        logger.exception(e)
        try:
            if bot:
                with (with_user_language(sender_id) if lang_code is None else with_language(lang=lang_code)):
                    await bot.send_message(chat_id=chat_id, text=_("ERROR"), reply_to_message_id=reply_to_message_id)
                    await bot.send_message(chat_id=CHAT_ID_FOR_LOG, text=_("YOUTUBE_COOKIE_EXPIRED"))
        except Exception as e:
            logger.exception(f"error in send notif to admin for session expired : {e}")
    
    except Exception as e:
        if bot:
            with (with_user_language(sender_id) if lang_code is None else with_language(lang=lang_code)):
                await bot.send_message(chat_id=chat_id, text=_("ERROR"), reply_to_message_id=reply_to_message_id)
        logger.exception(e)

    finally:

        try:
            await bot.delete_message(chat_id=chat_id, message_id=wait_message_id)
            logger.info(f"Deleted wait message {wait_message_id} for user {sender_id}")
        except Exception as e:
            logger.exception(f"Failed to delete wait message {wait_message_id} for user {sender_id}: {e}")
        
        try:
            await bot.session.close()
            logger.info(f"Closed bot session for user {sender_id}")
        except Exception as e:
            logger.exception(f"Failed to close bot session for user {sender_id}: {e}")

        logger.info(f"Finished youtube_get_media_info_task for URL: {url} and sender_id: {sender_id}")

        if isinstance(downloader, YouTubeDownloader):
            downloader.remove_cookie()


def youtube_get_media_info_task(url: str, chat_id: int, sender_id: int, wait_message_id: int, reply_to_message_id: int, lang_code: str | None = None) -> dict | None:
    """
    Get media info from YouTube URL without downloading the media.

    Args:
        url (str): The YouTube URL to extract media info from.
        chat_id (int): The ID of the chat requesting the info.
        sender_id (int): The ID of the user requesting the info.
        wait_message_id (int): The ID of the wait message.
        reply_to_message_id (int): The ID of the url message
        lang_code (str | None, optional): Language code for translations. Defaults to None.

    Returns:
        dict | None: A dictionary containing media information or None if extraction fails.
    """

    loop = asyncio.get_event_loop()
    result = loop.run_until_complete(
        _youtube_get_media_info_task(
            url=url,
            chat_id=chat_id,
            sender_id=sender_id, 
            wait_message_id=wait_message_id,
            reply_to_message_id=reply_to_message_id,
            lang_code=lang_code
        )
    )
    return result
