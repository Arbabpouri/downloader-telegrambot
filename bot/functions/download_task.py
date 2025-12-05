import ffmpeg
import re
import os
import asyncio
from aiogram import Bot
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer
from aiogram.types import URLInputFile, FSInputFile
from aiogram.enums import ParseMode
from functions.step_functions import delete_step
from settings.database import SessionLocal
from settings.config import MEDIA_CHANNEL, DELETE_MEDIA_TIME_LIMIT, BOT_TOKEN, BOT_USERNAME, BOT_NAME, TELEGRAM_API_URL
from models.medias_model import MediaModel
from downloaders.instagram import InstagramDownloaderV2
from downloaders.soundcloud import SoundCloudDownloader
from downloaders.tiktok import TikTokDownloader
from downloaders.pinterest import PinterestDownloader
from downloaders.twitter import TwitterDownloader
from downloaders.youtube import YouTubeDownloader
from downloaders.base import Media
from functions.translator import _, with_language


def get_video_duration(path: str) -> float | int | None:
    """
    Return duration of video in seconds using ffmpeg-python
    """
    try:

        probe = ffmpeg.probe(path)

        duration = float(probe['format']['duration'])
        return duration
    except ffmpeg.Error as e:
        print("FFmpeg error:", e)
        return None


async def auto_upload_media(
    client: Bot,
    chat_id: int,
    media: Media,
    media_path: str,
    caption: str,
    reply_to_message_id: int,
    send_as_document: bool = False
):

    try:

        if media_path and media_path.startswith("http://") or media_path.startswith("https://"):
            input_file = URLInputFile(media_path)
        
        else:
            if not os.path.exists(media_path):
                raise FileNotFoundError(media_path)

            input_file = FSInputFile(media_path)

        ext = (media.media_type or media_path.split(".")[-1]).lower()
        
        if ext in ['mp4', 'mov', 'webm', 'mkv', 'avi']:

            if not media.duration and media.media_path:
                media.duration = get_video_duration(media.media_path)
                if media.duration:
                    media.duration = int(media.duration)

            return await client.send_video(
                chat_id,
                video=input_file,
                width=media.width,
                height=media.height,
                duration=media.duration,
                supports_streaming=True,
                caption=caption,
                reply_to_message_id=reply_to_message_id,
                parse_mode=ParseMode.HTML)

        elif ext in ['mp3', 'm4a', 'wav', 'flac', 'aac', 'ogg']:
            return await client.send_audio(
                chat_id,
                audio=input_file,
                duration=media.duration,
                caption=caption,
                reply_to_message_id=reply_to_message_id,
                parse_mode=ParseMode.HTML)

        elif ext in ['jpg', 'jpeg', 'png', 'gif', 'webp', 'bmp', 'tiff']:
            return await client.send_photo(
                chat_id,
                photo=input_file,
                caption=caption,
                reply_to_message_id=reply_to_message_id,
                parse_mode=ParseMode.HTML)

        if send_as_document:
            return await client.send_document(
                chat_id,
                document=input_file,
                caption=caption,
                reply_to_message_id=reply_to_message_id,
                parse_mode=ParseMode.HTML)

        return None

    except Exception as e:
        print('error in send media auto :', e)
        return None


async def _download_task(
    sender_id: int, 
    chat_id: int, 
    language_code: str,
    url: str, reply_to_message_id: int,
    wait_message_id: int
) -> None:
    
    client = None
    downloader = None
    is_delete = False
    media_sended = None
    medias = None

    try:

        if re.match(r"(http(s)?:\/\/)?(www\.)?(instagram\.com\/.+)", url):
            downloader = InstagramDownloaderV2(url)

        elif re.match(r"https?://(?:www\.)?(?:m\.|on\.)?soundcloud\.com/[^\s]+", url):
            downloader = SoundCloudDownloader(url)

        elif re.match(r"(((http(s?):\/\/)?)?(www)?(\.)?(vm|vt)?(\.)tiktok.com\/.*)", url):
            downloader = TikTokDownloader(url)

        elif re.match(r"((http(s)?:\/\/))?(www\.)?(?:[\w-]+\.)*(?:pinterest\.[a-z.]+\/pin\/[\w\-\/]+|pinterest\.[a-z.]+\/[\w.-]+\/[\w.-]+|pinterest\.[a-z.]+\/[\w.-]+|pin\.it\/[\w]+)", url):
            downloader = PinterestDownloader(url)

        elif re.match(r"(http(s)?:\/\/)?(www\.)?(twitter\.com|x\.com)\/[A-Za-z0-9_]+", url):
            downloader = TwitterDownloader(url)
            is_delete = True

        elif re.match(r"(http(s)?:\/\/)?(www\.)?(m\.)?((youtu\.be\/.+)|(youtube\.com\/.+))", url):
            downloader = YouTubeDownloader(url)

        else:
            return

        medias = await downloader.get_medias()
        tg_api_session = AiohttpSession(api=TelegramAPIServer.from_base(TELEGRAM_API_URL))
        client = Bot(token=BOT_TOKEN, session=tg_api_session)

        with with_language(language_code):
            if not medias:
                await client.send_message(
                    chat_id,
                    _("MEDIA_NOT_FOUND"),
                    reply_to_message_id=reply_to_message_id)

            elif medias.STATUS is None:
                await client.send_message(
                    chat_id,
                    _("MEDIA_NOT_FOUND"),
                    reply_to_message_id=reply_to_message_id,
                    parse_mode=ParseMode.HTML)

            elif medias.STATUS is False:
                await client.send_message(
                    chat_id,
                    _("ERROR"),
                    reply_to_message_id=reply_to_message_id,
                    parse_mode=ParseMode.HTML)

            else:

                for index, media in enumerate(medias.MEDIAS):

                    try:

                        media_sended = None

                        uploading_message = await client.send_message(chat_id, _("UPLOADING"), parse_mode=ParseMode.HTML)

                        caption = _("MEDIA_DOWNLOADED").format(
                            title=medias.TITLE or "",
                            description=medias.DESCRIPTION or "",
                            BOT_USERNAME=BOT_USERNAME or "",
                            BOT_NAME=BOT_NAME or ""
                        )

                        if isinstance(downloader, TwitterDownloader):
                            if not media.media_path:
                                downloaded_media = await downloader.download_media(
                                    index=index)
                                if not downloaded_media or not downloaded_media.media_path:
                                    continue
                                media = downloaded_media

                            media_sended = await auto_upload_media(
                                client=client,
                                chat_id=chat_id,
                                media=media,
                                media_path=media.media_path,
                                caption=caption,
                                reply_to_message_id=reply_to_message_id,
                                send_as_document=True,
                            )
                            continue

                        media_sended = await auto_upload_media(
                            client=client,
                            chat_id=chat_id,
                            media=media,
                            media_path=media.download_url,
                            caption=caption,
                            reply_to_message_id=reply_to_message_id,
                            send_as_document=False)

                        if not media_sended:

                            if media.media_path:
                                media_path = media.media_path
                            else:
                                media_path = await downloader.download_media(
                                    index=index)

                                if media_path:
                                    media_path = media_path.media_path
                                else:
                                    continue

                            media_sended = await auto_upload_media(
                                client=client,
                                chat_id=chat_id,
                                media=media,
                                media_path=media.media_path,
                                caption=caption,
                                reply_to_message_id=reply_to_message_id,
                                send_as_document=True)

                    finally:

                        if uploading_message:
                            await uploading_message.delete()

                        if media_sended:

                            try:

                                channel_id = MEDIA_CHANNEL if str(
                                    MEDIA_CHANNEL).startswith("-100") else int(
                                        f"-100{MEDIA_CHANNEL}")
                                saved_media = await client.copy_message(
                                    chat_id=channel_id,
                                    from_chat_id=chat_id,
                                    message_id=media_sended.message_id,
                                    caption=caption,
                                    parse_mode=ParseMode.HTML)

                                if saved_media:

                                    with SessionLocal() as session:

                                        media_model = MediaModel(
                                            url=url,
                                            channel_id=MEDIA_CHANNEL,
                                            post_id=saved_media.message_id,
                                        )

                                        session.add(media_model)
                                        session.commit()

                            except Exception as e:
                                print(e)

    except Exception as e:
        print(e)
        if client:
            try:
                with with_language(language_code):
                    await client.send_message(
                        chat_id,
                        _("ERROR"),
                        reply_to_message_id=reply_to_message_id,
                        parse_mode=ParseMode.HTML)
            except:
                pass

    finally:

        delete_step(sender_id)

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
                        _("DELETE_MEDIA_WARN").format(
                            DELETE_MEDIA_TIME_LIMIT=DELETE_MEDIA_TIME_LIMIT),
                        reply_to_message_id=media_sended.message_id,
                        parse_mode=ParseMode.HTML)
                await asyncio.sleep(DELETE_MEDIA_TIME_LIMIT)
                await media_sended.delete()
            except:
                pass

        if downloader and isinstance(downloader, YouTubeDownloader):
            try:
                downloader.remove_cookie()
            except:
                pass

        if downloader and medias and medias.STATUS is True:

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


def download_task(sender_id: int, chat_id: int, language_code: str, url: str,
                  reply_to_message_id: int, wait_message_id: int) -> None:
    loop = asyncio.get_event_loop()
    loop.run_until_complete(
        _download_task(sender_id=sender_id,
                       chat_id=chat_id,
                       language_code=language_code,
                       url=url,
                       reply_to_message_id=reply_to_message_id,
                       wait_message_id=wait_message_id))
