import ffmpeg
import os
import asyncio
import shortuuid
from pydantic import HttpUrl
from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.types.inline_keyboard_markup import InlineKeyboardMarkup
from aiogram.types.inline_keyboard_button import InlineKeyboardButton
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer
from aiogram.types import FSInputFile, URLInputFile
from aiogram.enums import ParseMode
from bot.functions.step_functions import delete_step
from bot.settings.database import SessionLocal
from bot.settings.config import MEDIA_CHANNEL, DELETE_MEDIA_TIME_LIMIT, BOT_TOKEN, BOT_USERNAME, BOT_NAME, TELEGRAM_API_URL, CHAT_ID_FOR_LOG
from bot.models.medias_model import MediaModel
from bot.buttons.inline_buttons import InlineButtonsData
from bot.downloaders.get_downloaders import get_downloader
from bot.downloaders.twitter import TwitterDownloader
from bot.downloaders.youtube import YouTubeDownloader
from bot.downloaders.base import Media
from bot.functions.translator import _, with_language
from bot.utils.exceptions import SessionExpiredError

# LOGGER
from bot.settings.logger import setup_logger
logger = setup_logger("Downloader")


def get_video_info(path: str) -> dict | None:
    """
        Return a dict with keys : [duration, width, height]
    """
    try:
        logger.debug(f"Probing video duration: {path}")
        probe = ffmpeg.probe(path)
        duration = float(probe['format']['duration'])
        info = next(s for s in probe["streams"] if s["codec_type"] == "video")
        width = info.get('width', 320)
        height = info.get('height', 320)

        logger.info(f"Video duration/width/height detected: {duration}s/{width}/{height} ({path})")
        return {
            'duration': duration,
            'width': width,
            'height': height, 
        }
    except ffmpeg.Error as e:
        logger.exception(f"FFmpeg error on probe: {e}")
        return None

async def auto_upload_media(
    client: Bot,
    chat_id: int,
    media: Media,
    media_path: str,
    caption: str,
    reply_to_message_id: int,
    send_as_document: bool = False,
    buttons: InlineKeyboardMarkup | None = None
):
    try:

        logger.debug("Uploading media")

        if not os.path.exists(media_path):
            raise FileNotFoundError(media_path)
        input_file = FSInputFile(media_path)

        ext = (media.media_type or media_path.split(".")[-1]).lower()
        
        thumbnail_file = None
        if media.thumbnail:
            
            if isinstance(media.thumbnail, HttpUrl):
                thumbnail_file = URLInputFile(media.thumbnail.unicode_string())
            elif isinstance(media.thumbnail, str) and os.path.exists(media.thumbnail):
                thumbnail_file = FSInputFile(media.thumbnail)

        if ext in ['mp4', 'mov', 'webm', 'mkv', 'avi']:

            if not media.duration and media.media_path:
                media_info = get_video_info(media.media_path)
                if media_info:
                    media.duration = int(media_info.get('duration'))
                    media.width = media_info.get('width', None)
                    media.height = media_info.get('height', None)

            logger.info(f"Sending video: {media_path}")
            button = [
                InlineKeyboardButton(text=_("EXTRACT_AUDIO_BUTTON"), callback_data=InlineButtonsData.EXTRACT_AUDIO.decode()),
            ]

            if buttons is None:

                buttons = InlineKeyboardMarkup(
                    inline_keyboard=[
                        button
                    ],
                )
            
            else:

                buttons.inline_keyboard.append(button)

            return await client.send_video(
                chat_id,
                video=input_file,
                width=media.width,
                height=media.height,
                duration=media.duration,
                thumbnail=thumbnail_file,
                supports_streaming=True,                
                caption=caption,
                reply_to_message_id=reply_to_message_id,
                parse_mode=ParseMode.HTML,
                reply_markup=buttons
            )

        elif ext in ['mp3', 'm4a', 'wav', 'flac', 'aac', 'ogg']:
            logger.info(f"Sending audio: {media_path}")
            return await client.send_audio(
                chat_id,
                audio=input_file,
                duration=media.duration,
                caption=caption,
                thumbnail=thumbnail_file,
                reply_to_message_id=reply_to_message_id,
                parse_mode=ParseMode.HTML,
                reply_markup=buttons,
            )

        elif ext in ['jpg', 'jpeg', 'png', 'gif', 'webp', 'bmp', 'tiff']:
            logger.info(f"Sending photo: {media_path}")
            return await client.send_photo(
                chat_id,
                photo=input_file,
                caption=caption,
                reply_to_message_id=reply_to_message_id,
                parse_mode=ParseMode.HTML,
                reply_markup=buttons,
            )

        if send_as_document:
            logger.info(f"Sending as document: {media_path}")
            return await client.send_document(
                chat_id,
                document=input_file,
                caption=caption,
                reply_to_message_id=reply_to_message_id,
                parse_mode=ParseMode.HTML,
                reply_markup=buttons,
            )

        return None

    except Exception as e:
        logger.exception(f"Error in auto_upload_media ({media_path}): {e}")
        return None

async def _download_task(
    sender_id: int,
    chat_id: int,
    language_code: str,
    url: str,
    reply_to_message_id: int,
    wait_message_id: int,
    format_id: str | None = None
) -> None:
    
    """
    RQ Worker to handle download tasks.
    ️Args:
        sender_id (int): ID of the user who initiated the download.
        chat_id (int): ID of the chat where the download was requested.
        language_code (str): Language code for localization.
        url (str): URL of the media to download.
        reply_to_message_id (int): Message ID to reply to.
        wait_message_id (int): Message ID of the wait message to delete after completion.
        format_id (str | None): Selected format ID for download (if applicable).
    ️Returns:
        None
    ️Raises:
        None
    ️Description:
        This function is executed by an RQ worker to process download tasks. It initializes the download process,
        handles media retrieval, uploads the media to the chat, and manages cleanup operations.
    """

    logger.info(f"Starting download task | chat={chat_id} url={url}")

    client = None
    downloader = None
    is_delete = False
    media_sended = None
    medias = None
    uploading_message = None

    try:
        # Detect downloader
        
        logger.info("Fetching medias from source...")
        downloader = get_downloader(url=url)
        if not downloader:
            return
        
        is_delete = True if isinstance(downloader, TwitterDownloader) else False

        for i in range(3):
            medias = await downloader.get_medias()
            if medias and medias.STATUS:
                break

        logger.debug("Medias received")

        tg_api_session = AiohttpSession(api=TelegramAPIServer.from_base(TELEGRAM_API_URL))
        client = Bot(token=BOT_TOKEN, session=tg_api_session, default=DefaultBotProperties(parse_mode=ParseMode.HTML))

        with with_language(language_code):

            if not medias:
                logger.warning("No media found")
                await client.send_message(chat_id, _("MEDIA_NOT_FOUND"), reply_to_message_id=reply_to_message_id)
                return
            
            elif not medias.STATUS:
                logger.warning(f"Downloader returned STATUS={medias.STATUS}")
                await client.send_message(
                    chat_id,
                    _("MEDIA_NOT_FOUND") if medias.STATUS is None else _("ERROR"),
                    reply_to_message_id=reply_to_message_id, 
                    parse_mode=ParseMode.HTML
                )
                return

            # Upload medias

            description = medias.DESCRIPTION or ""
            is_caption_truncated = len(description) > 500
            visible_description = description[:500]
            if is_caption_truncated:
                visible_description = f"{visible_description}…"
                media_code = shortuuid.uuid()

            caption = _("MEDIA_DOWNLOADED").format(
                title=medias.TITLE or "",
                description=visible_description,
                BOT_USERNAME=BOT_USERNAME or "",
                BOT_NAME=BOT_NAME or ""
            )

            uploading_message = await client.send_message(chat_id, _("UPLOADING"))
            channel_id = MEDIA_CHANNEL if str(MEDIA_CHANNEL).startswith("-100") else int(f"-100{MEDIA_CHANNEL}")
            total_medias = len(medias.MEDIAS) - 1

            for index, media in enumerate(medias.MEDIAS):

                logger.info(f"Processing media #{index} → {media.media_path or 'media url'}")

                try:
                    
                    downloaded = (
                        await downloader.download_media(index=index) if not isinstance(downloader, YouTubeDownloader) 
                        else await downloader.download_media(index=index, format_id=format_id)
                    )

                    if downloaded:

                        buttons = None if not (is_caption_truncated and index >= total_medias) else InlineKeyboardMarkup(
                            inline_keyboard=[
                                [
                                    InlineKeyboardButton(
                                        text=_("GET_MEDIA_CAPTION_BUTTON"), 
                                        callback_data=InlineButtonsData.get_media_caption(media_code)
                                    ),
                                ],
                            ],
                        )

                        media_sended = await auto_upload_media(
                            client=client,
                            chat_id=chat_id,
                            media=media,
                            media_path=downloaded.media_path,
                            caption=caption,
                            reply_to_message_id=reply_to_message_id,
                            send_as_document=True,
                            buttons=buttons
                        )
                    
                        if not media_sended:
                            continue

                        saved_media = await client.copy_message(
                            chat_id=channel_id,
                            from_chat_id=chat_id,
                            message_id=media_sended.message_id,
                            caption=caption,
                            reply_markup=media_sended.reply_markup
                        )

                        if not saved_media:
                            continue

                        # Save media info in database
                        with SessionLocal() as session:
                            media_model = MediaModel(
                                url=url,
                                channel_id=MEDIA_CHANNEL,
                                post_id=saved_media.message_id,
                                media_quality=format_id
                            )
                            session.add(media_model)
                            session.commit()

                            if index == 0 and is_caption_truncated:
                                session.refresh(media_model)
                                media_model.media_title = medias.TITLE
                                media_model.media_caption = medias.DESCRIPTION
                                media_model.media_code = media_code
                                session.commit()

                            logger.info(f"Media saved to channel: {saved_media.message_id}")
                
                except SessionExpiredError:
                    raise

                except Exception as e:
                    logger.exception(f"Failed upload and save: {e}")

    except SessionExpiredError as e:
        logger.exception(e)
        try:
            if client:
                with with_language(language_code):
                    await client.send_message(chat_id, _("ERROR"), reply_to_message_id=reply_to_message_id)
                    await client.send_message(CHAT_ID_FOR_LOG, _("YOUTUBE_COOKIE_EXPIRED"))
        except Exception as e:
            logger.exception(e)

    except Exception as e:
        logger.exception(f"Task failed: {e}")

        try:
            if client:
                with with_language(language_code):
                    await client.send_message(chat_id, _("ERROR"), reply_to_message_id=reply_to_message_id)
        except:
            pass

    finally:

        delete_step(sender_id)

        if uploading_message:
            await uploading_message.delete()

        if client and wait_message_id:
            try:
                await client.delete_messages(chat_id, [wait_message_id])
            except:
                pass

        if client and is_delete and media_sended:
            try:
                with with_language(language_code):
                    await client.send_message(
                        chat_id,
                        _("DELETE_MEDIA_WARN").format(DELETE_MEDIA_TIME_LIMIT=DELETE_MEDIA_TIME_LIMIT),
                        reply_to_message_id=media_sended.message_id,
                        parse_mode=ParseMode.HTML
                    )
                await asyncio.sleep(DELETE_MEDIA_TIME_LIMIT)
                await media_sended.delete()
            except:
                pass

        if downloader and isinstance(downloader, YouTubeDownloader):
            try:
                downloader.remove_cookie()
            except:
                pass

        if downloader and medias and medias.STATUS:
            for media in downloader.medias.MEDIAS:
                try:
                    if media.media_path and os.path.exists(media.media_path):
                        os.remove(media.media_path)
                except:
                    pass

        if client:
            try:
                await client.close()
            except:
                pass

def download_task(
    sender_id: int, 
    chat_id: int, 
    language_code: str, 
    url: str,
    reply_to_message_id: int,
    wait_message_id: int,
    format_id: str | None = None
) -> None:
    
    """
    RQ Worker to handle download tasks.
    ️Args:
        sender_id (int): ID of the user who initiated the download.
        chat_id (int): ID of the chat where the download was requested.
        language_code (str): Language code for localization.
        url (str): URL of the media to download.
        reply_to_message_id (int): Message ID to reply to.
        wait_message_id (int): Message ID of the wait message to delete after completion.
        format_id (str | None): Selected format ID for download (if applicable).
    ️Returns:
        None
    ️Raises:
        None
    ️Description:
        This function is executed by an RQ worker to process download tasks. It initializes the download process,
        handles media retrieval, uploads the media to the chat, and manages cleanup operations.
    """

    logger.info(f"RQ Worker: Running task on URL: {url}")

    loop = asyncio.get_event_loop()
    loop.run_until_complete(
        _download_task(
            sender_id=sender_id,
            chat_id=chat_id,
            language_code=language_code,
            url=url,
            reply_to_message_id=reply_to_message_id,
            wait_message_id=wait_message_id,
            format_id=format_id
        )
    )
