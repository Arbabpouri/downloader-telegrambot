import ffmpeg
import re
import os
import asyncio
from typing import Optional
from aiogram.types.inline_keyboard_markup import InlineKeyboardMarkup
from aiogram.types.inline_keyboard_button import InlineKeyboardButton
from aiogram import Bot
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer
from aiogram.types import URLInputFile, FSInputFile
from aiogram.enums import ParseMode
from functions.step_functions import delete_step
from settings.database import SessionLocal
from settings.config import MEDIA_CHANNEL, DELETE_MEDIA_TIME_LIMIT, BOT_TOKEN, BOT_USERNAME, BOT_NAME, TELEGRAM_API_URL
from models.medias_model import MediaModel
from models.user_model import UserModel
from buttons.inline_buttons import InlineButtonsData
from downloaders.instagram import InstagramDownloaderV2
from downloaders.soundcloud import SoundCloudDownloader
from downloaders.tiktok import TikTokDownloader
from downloaders.pinterest import PinterestDownloader
from downloaders.twitter import TwitterDownloader
from downloaders.youtube import YouTubeDownloader
from downloaders.base import Media
from functions.translator import _, with_language, with_user_language

# LOGGER
from settings.logger import setup_logger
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
):
    try:

        logger.debug("Uploading media")

        if media_path and (media_path.startswith("http://") or media_path.startswith("https://")):
            input_file = URLInputFile(media_path)
        
        else:
            if not os.path.exists(media_path):
                raise FileNotFoundError(media_path)
            input_file = FSInputFile(media_path)

        ext = (media.media_type or media_path.split(".")[-1]).lower()

        if ext in ['mp4', 'mov', 'webm', 'mkv', 'avi']:
            if not media.duration and media.media_path:
                media_info = get_video_info(media.media_path)
                if media_info:
                    media.duration = int(media_info.get('duration'))
                    media.width = media_info.get('width', None)
                    media.height = media_info.get('height', None)

            logger.info(f"Sending video: {media_path}")

            return await client.send_video(
                chat_id,
                video=input_file,
                width=media.width,
                height=media.height,
                duration=media.duration,
                supports_streaming=True,                
                caption=caption,
                reply_to_message_id=reply_to_message_id,
                parse_mode=ParseMode.HTML,
            )

        elif ext in ['mp3', 'm4a', 'wav', 'flac', 'aac', 'ogg']:
            logger.info(f"Sending audio: {media_path}")
            return await client.send_audio(
                chat_id,
                audio=input_file,
                duration=media.duration,
                caption=caption,
                reply_to_message_id=reply_to_message_id,
                parse_mode=ParseMode.HTML,
            )

        elif ext in ['jpg', 'jpeg', 'png', 'gif', 'webp', 'bmp', 'tiff']:
            logger.info(f"Sending photo: {media_path}")
            return await client.send_photo(
                chat_id,
                photo=input_file,
                caption=caption,
                reply_to_message_id=reply_to_message_id,
                parse_mode=ParseMode.HTML,
            )

        if send_as_document:
            logger.info(f"Sending as document: {media_path}")
            return await client.send_document(
                chat_id,
                document=input_file,
                caption=caption,
                reply_to_message_id=reply_to_message_id,
                parse_mode=ParseMode.HTML,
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
    wait_message_id: int
) -> None:

    logger.info(f"Starting download task | chat={chat_id} url={url}")

    client = None
    downloader = None
    is_delete = False
    media_sended = None
    medias = None
    uploading_message = None
    first_media_message_id: int | None = None

    try:
        # Detect downloader
        if re.match(r"(http(s)?:\/\/)?(www\.)?(instagram\.com\/.+)", url):
            downloader = InstagramDownloaderV2(url)
            logger.debug("Instagram downloader selected")

        elif re.match(r"https?://(?:www\.)?(?:m\.|on\.)?soundcloud\.com/[^\s]+", url):
            downloader = SoundCloudDownloader(url)
            logger.debug("SoundCloud downloader selected")

        elif re.match(r"(((http(s?):\/\/)?)?(www)?(\.)?(vm|vt)?(\.)tiktok.com\/.*)", url):
            downloader = TikTokDownloader(url)
            logger.debug("TikTok downloader selected")

        elif re.match(r"((http(s)?:\/\/))?(www\.)?(?:[\w-]+\.)*(?:pinterest\.[a-z.]+\/pin\/[\w\-\/]+|pinterest\.[a-z.]+\/[\w.-]+\/[\w.-]+|pinterest\.[a-z.]+\/[\w.-]+|pin\.it\/[\w]+)", url):
            downloader = PinterestDownloader(url)
            logger.debug("Pinterest downloader selected")

        elif re.match(r"(http(s)?:\/\/)?(www\.)?(twitter\.com|x\.com)\/[A-Za-z0-9_]+", url):
            downloader = TwitterDownloader(url)
            is_delete = True
            logger.debug("Twitter downloader selected")

        elif re.match(r"(http(s)?:\/\/)?(www\.)?(m\.)?((youtu\.be\/.+)|(youtube\.com\/.+))", url):
            downloader = YouTubeDownloader(url)
            logger.debug("YouTube downloader selected")

        else:
            logger.warning(f"No downloader matched URL: {url}")
            return

        logger.info("Fetching medias from source...")

        for i in range(3):
            medias = await downloader.get_medias()
            if medias and medias.STATUS:
                break

        logger.debug("Medias received")

        tg_api_session = AiohttpSession(api=TelegramAPIServer.from_base(TELEGRAM_API_URL))
        client = Bot(token=BOT_TOKEN, session=tg_api_session)

        with with_language(language_code):

            if not medias:
                logger.warning("No media found")
                await client.send_message(chat_id, _("MEDIA_NOT_FOUND"), reply_to_message_id=reply_to_message_id)
                return
            
            elif medias.STATUS == 401:
                logger.warning("Youtube Downloader cookie ecpired")
                with SessionLocal() as session:
                    get_admin = session.query(UserModel).filter_by(is_admin=True).first()
                    if get_admin:
                        await client.send_message(get_admin.user_id, _("YOUTUBE_COOKIE_EXPIRED"))
                        return

            elif medias.STATUS is None:
                logger.warning("Downloader returned STATUS=None")
                await client.send_message(chat_id, _("MEDIA_NOT_FOUND"),reply_to_message_id=reply_to_message_id, parse_mode=ParseMode.HTML)
                return

            elif medias.STATUS is False:
                logger.error("Downloader returned STATUS=False")
                await client.send_message(chat_id, _("ERROR"),reply_to_message_id=reply_to_message_id, parse_mode=ParseMode.HTML)
                return

            # Upload medias

            caption = _("MEDIA_DOWNLOADED").format(
                title=medias.TITLE or "",
                description=(medias.DESCRIPTION or "")[:500],
                BOT_USERNAME=BOT_USERNAME or "",
                BOT_NAME=BOT_NAME or ""
            )
            media_id_for_caption_button = None

            uploading_message = await client.send_message(chat_id, _("UPLOADING"), parse_mode=ParseMode.HTML)
            channel_id = MEDIA_CHANNEL if str(MEDIA_CHANNEL).startswith("-100") else int(f"-100{MEDIA_CHANNEL}")

            for index, media in enumerate(medias.MEDIAS):

                logger.info(f"Processing media #{index} → {media.media_path or 'media url'}")

                try:

                    # Try uploading via URL
                    media_sended = await auto_upload_media(
                        client=client,
                        chat_id=chat_id,
                        media=media,
                        media_path=media.download_url,
                        caption=caption,
                        reply_to_message_id=reply_to_message_id,
                        send_as_document=False
                    )

                    # Fallback: download file then upload
                    if not media_sended:
                        logger.debug("URL upload failed, downloading...")
                        downloaded = await downloader.download_media(index=index)
                        if downloaded:
                            media_sended = await auto_upload_media(
                                client=client,
                                chat_id=chat_id,
                                media=media,
                                media_path=downloaded.media_path,
                                caption=caption,
                                reply_to_message_id=reply_to_message_id,
                                send_as_document=True
                            )

                    # Save in media channel
                    if media_sended:
                        if first_media_message_id is None:
                            first_media_message_id = media_sended.message_id

                        saved_media = await client.copy_message(
                            chat_id=channel_id,
                            from_chat_id=chat_id,
                            message_id=media_sended.message_id,
                            caption=caption,
                            parse_mode=ParseMode.HTML
                        )

                        # Save media info in database
                        if saved_media:

                            with SessionLocal() as session:
                                media_model = MediaModel(
                                    url=url,
                                    channel_id=MEDIA_CHANNEL,
                                    post_id=saved_media.message_id
                                )
                                session.add(media_model)
                                session.commit()

                                if index == 0 and len(medias.DESCRIPTION) > 500:
                                    session.refresh(media_model)
                                    media_model.media_title = medias.TITLE
                                    media_model.media_caption = medias.DESCRIPTION
                                    media_id_for_caption_button = media_model.id
                                    session.commit()

                            logger.info(f"Media saved to channel: {saved_media.message_id}")

                except Exception as e:

                    logger.exception(f"Failed upload and save: {e}")

            if media_id_for_caption_button:

                button = InlineKeyboardMarkup(
                    inline_keyboard=[
                        [
                            InlineKeyboardButton(
                                text=_("GET_MEDIA_CAPTION_BUTTON"), 
                                callback_data=InlineButtonsData.get_media_caption(media_id_for_caption_button)
                            ),
                        ],
                    ],
                )
                if isinstance(downloader, TwitterDownloader):
                    target_message_id = first_media_message_id or (media_sended.message_id if media_sended else None)
                    if target_message_id:
                        await client.edit_message_reply_markup(
                            chat_id=chat_id,
                            message_id=target_message_id,
                            reply_markup=button,
                        )
                else:
                    await client.send_message(
                        chat_id=chat_id,
                        text=_("GET_MEDIA_CAPTION"),
                        reply_markup=button,
                        reply_to_message_id=reply_to_message_id,
                        parse_mode=ParseMode.HTML
                    )

    except Exception as e:
        logger.exception(f"Task failed: {e}")

        if client:
            try:
                with with_language(language_code):
                    await client.send_message(chat_id, _("ERROR"), reply_to_message_id=reply_to_message_id, parse_mode=ParseMode.HTML)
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
    wait_message_id: int
) -> None:

    logger.info(f"RQ Worker: Running task on URL: {url}")

    loop = asyncio.get_event_loop()
    loop.run_until_complete(
        _download_task(
            sender_id=sender_id,
            chat_id=chat_id,
            language_code=language_code,
            url=url,
            reply_to_message_id=reply_to_message_id,
            wait_message_id=wait_message_id
        )
    )
