from typing import Optional
from telethon.events import NewMessage, StopPropagation, CallbackQuery
from telethon.custom import Message
from telethon.types import PeerChannel
from telethon.errors import UserBlockedError, UserIsBlockedError
from telethon.tl.functions.messages import SendReactionRequest
from telethon.tl.types import ReactionEmoji, PeerChannel, MessageMediaDocument
from bot.functions.filters_functions import set_filter
from bot.functions.step_functions import set_step, delete_step, Parts
from bot.functions.check_user import check_join
from bot.downloaders.get_downloaders import get_downloader
from bot.workers.task.download_task import download_task
from bot.workers.task.extract_audio import extract_audio
from bot.workers.task.youtube_media_info_task import youtube_get_media_info_task
from bot.workers.queues import download_tasks_queue
from bot.downloaders.youtube import YouTubeDownloader
from bot.buttons.inline_buttons import InlineButtonsData
from bot.models.medias_model import MediaModel
from bot.settings.client import client
from bot.settings.database import SessionLocal, UserModel
from bot.settings.config import BOT_USERNAME, BOT_NAME
from bot.settings.logger import setup_logger
from bot.functions.translator import _, with_user_language, with_language, DEFAULT_LANGUAGE

logger = setup_logger(__name__)


async def search_media_in_db_and_get_from_telegram(url: str, quality: Optional[str] = None) -> list[Message]:
    
    try:
    
        with SessionLocal() as session:
    
            medias_in_db = session.query(MediaModel).filter_by(url=url, media_quality=quality).all()
            medias_geted = []
    
            if medias_in_db:
                
                for media in medias_in_db:
                
                    get_media = await client.get_messages(PeerChannel(media.channel_id), ids=media.post_id)
                    
                    if not get_media:
                        logger.warning(
                            f"media with id : {media.post_id} not found in {media.channel_id}, deleting media with url : {url} from db"
                        )

                        for media in medias_in_db:
                            session.delete(media)

                        session.commit()
                        break

                    medias_geted.append(get_media)
                else:
                    logger.info(f"medias with url: {url} and quality : {quality} founded")
                    return medias_geted

    except Exception as e:
        logger.exception(e)
    
    return []
        

# region CallBackQuery Handlers

@client.on(CallbackQuery(func=lambda e: set_filter(e, is_group_chat=True, data_or_text=e.data.decode(), startswith=InlineButtonsData.GET_MEDIA_CAPTION.decode())))
async def get_media_caption(event: CallbackQuery.Event) -> None:

    try:
        
        data = event.data.decode()
        media_code: str = data.split('_')[-1]
                
        with SessionLocal() as session:
            
            media = (
                session.query(MediaModel).filter_by(media_id=int(media_code)).first() if media_code.isnumeric() 
                else session.query(MediaModel).filter_by(media_code=media_code).first()
            )

            if not (media and (media.media_title or media.media_caption)):
                return
            
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            lang = user.language_code if user and user.language_code else DEFAULT_LANGUAGE
            with with_language(lang=lang):
                caption = _("MEDIA_DOWNLOADED").format(
                    title=media.media_title or "",
                    description=media.media_caption,
                    BOT_USERNAME=BOT_USERNAME,
                    BOT_NAME=BOT_NAME
                )
                LIMIT_CHAR = 1000
                for i in range(0, len(caption), LIMIT_CHAR):
                    await event.reply(caption[i:i+LIMIT_CHAR], reply_to=event.query.msg_id)

    except Exception as e:
        print('error in get_media_caption :', e)
    
    finally:
        raise StopPropagation()


@client.on(CallbackQuery(func=lambda e: set_filter(e, is_group_chat=True, data_or_text=e.data.decode(), startswith=InlineButtonsData.EXTRACT_AUDIO.decode())))
async def extract_audio_callback(event: CallbackQuery.Event) -> None:

    try:
        
        job = None
        message = await event.get_message()

        if not (message.media and isinstance(message.media, MessageMediaDocument)):
            return

        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            user_lang = user.language_code if user and user.language_code else DEFAULT_LANGUAGE
        
        with with_language(lang=user_lang):
            wait_message = await event.reply(_("AUDIO_EXTRACTION_STARTED"))

        job = download_tasks_queue.enqueue(
            extract_audio,
            sender_id=event.sender_id,
            chat_id=event.chat_id,
            language_code=user_lang,
            message_id=event.message_id,
            wait_message_id=wait_message.id
        )

    except Exception as e:
        logger.exception("error in extract audio handler", exc_info=e)
    
    finally:

        if not job:
            delete_step(event.sender_id)
        raise StopPropagation()


@client.on(CallbackQuery(func=lambda e: set_filter(e, is_group_chat=True, data_or_text=e.data.decode(), startswith=InlineButtonsData.SEELCT_QUALITY.decode())))
async def select_quality_callback(event: CallbackQuery.Event) -> None:

    try:
        job = None
        set_step(event.sender_id, Parts.DOWNLOADING)

        data = event.data.decode()
        format_id: str = data.split('_')[-1]

        if not format_id:
            return

        message = await event.get_message()
        if  not message.reply_to_msg_id:
            logger.warning(f"{event.sender_id} with data {data}, No reply_to_msg_id found in the message.")
            return
        
        url_message = await client.get_messages(event.chat_id, ids=message.reply_to_msg_id)

        if not (url_message and url_message.message):
            logger.warning(f"{event.sender} with data {data}, URL message not found or invalid.")
            return

        url_text: str = url_message.message

        medias = await search_media_in_db_and_get_from_telegram(url_message.message, quality=format_id)
        if medias:
            logger.info(f"Send medias with quality {format_id} from db to : {event.sender_id} for url : {url_message.message}")
            for media in medias:
                try:
                    await client.send_message(event.chat_id, message=media, reply_to=url_message.id)
                except Exception as e:
                    logger.exception(e)
            return

        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            user_lang = user.language_code if user and user.language_code else DEFAULT_LANGUAGE
        
        with with_language(lang=user_lang):
            wait_message = await event.reply(_("PLEASE_WAIT"))
            job = download_tasks_queue.enqueue(
                download_task,
                sender_id=event.sender_id,
                chat_id=event.chat_id,
                url=url_text,
                reply_to_message_id=url_message.id,
                wait_message_id=wait_message.id,
                language_code=user_lang,
                format_id=format_id,
            )
    
    except Exception as e:
        logger.exception(e)
    
    finally:

        if not job:
            delete_step(event.sender_id)
        raise StopPropagation()


# endregion

# region NewMessage Handlers


@client.on(event=NewMessage(incoming=True, func=lambda e: set_filter(e, is_private_chat=True, is_group_chat=True) and e.message.message, pattern=r".*"))
async def download_media(event: Message) -> None:
    try:

        wait_message = None
        job = None
        downloader = get_downloader(event.message.message)
        
        if not downloader:
            if event.is_private:
                logger.info(f"Unsupported URL received from user {event.sender_id}: {event.message.message}")
                with with_user_language(event.sender_id):
                    await event.reply(_("SEND_PLATFORM_URL"))
            return

        with with_user_language(event.sender_id):
            with SessionLocal() as session:
                user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
                if event.is_group:
                    if user:
                        if not await check_join(event.sender_id, send_message=True):
                            return
                    else:
                        await event.reply(_("PLEASE_START_BOT"))
                        return

        await client(SendReactionRequest(peer=event.chat_id, msg_id=event.id, big=True, reaction=[ReactionEmoji('🫡')]))

        url = event.message.message

        medias_geted = await search_media_in_db_and_get_from_telegram(url=url) if not isinstance(downloader, YouTubeDownloader) else None

        if medias_geted:
            logger.info(f"Send media from db for sender id : {event.sender_id} woth url : {url}")
            for media in medias_geted:
                try:
                    await client.send_message(event.chat_id, media, reply_to=event.id)
                except Exception as e:
                    logger.exception(f"Error for sender id: {event.sender_id} with url: {url} : {e}")
            return

        with SessionLocal() as session:
            
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            language_code = user.language_code if user and user.language_code else None

        with with_language(lang=language_code):
            wait_message = await event.reply(_("PLEASE_WAIT"))
        
        if isinstance(downloader, YouTubeDownloader):
            # If the downloader is YouTubeDownloader, enqueue youtube_get_media_info_task
            job = download_tasks_queue.enqueue(
                youtube_get_media_info_task,
                url=url,
                chat_id=event.chat_id,
                sender_id=event.sender_id,
                wait_message_id=wait_message.id,
                reply_to_message_id=event.id,
                lang_code=language_code if language_code else DEFAULT_LANGUAGE,
                job_timeout=600,
            )
            logger.info(f"Enqueuing YouTube media info task for URL: {url} and sender_id: {event.sender_id}")

            return
        
        # For other downloaders, enqueue the standard download_task
        job = download_tasks_queue.enqueue(
            download_task,
            sender_id=event.sender_id,
            chat_id=event.chat_id,
            url=url,
            reply_to_message_id=event.id,
            wait_message_id=wait_message.id,
            language_code=language_code
        )
        logger.info(f"Enqueuing download task for URL: {url} and sender_id: {event.sender_id}")
        
        set_step(event.sender_id, Parts.DOWNLOADING)

    except (UserBlockedError, UserIsBlockedError):
        # User has blocked the bot, no action needed
        logger.info(f"Cannot send message to user {event.sender_id} because they have blocked the bot.")
        with with_user_language(event.sender_id):
            await event.reply(_("PLEASE_START_BOT"))
    except Exception as e:
        # General exception handling
        logger.exception(f"Error in download_media handler for user {event.sender_id}: {e}")
        with with_user_language(event.sender_id):
            await event.reply(_("ERROR"))
    finally:
        # Ensure that the StopPropagation is raised to prevent further handling

        if not job:
            delete_step(event.sender_id)
        raise StopPropagation


# endregion
