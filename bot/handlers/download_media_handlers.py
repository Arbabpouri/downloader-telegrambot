from rq import Queue
from redis import Redis
from telethon.events import NewMessage, StopPropagation, CallbackQuery
from telethon.custom import Message
from telethon.errors import UserBlockedError, UserIsBlockedError
from telethon.tl.functions.messages import SendReactionRequest
from telethon.tl.types import ReactionEmoji, PeerChannel, MessageMediaDocument
from functions.filters_functions import set_filter
from functions.step_functions import set_step, delete_step, Parts
from functions.check_user import check_join
from downloaders.get_downloaders import get_downloader
from workers.task.download_task import download_task
from workers.task.extract_audio import extract_audio
from workers.task.youtube_media_info_task import youtube_get_media_info_task
from downloaders.youtube import YouTubeDownloader
from buttons.inline_buttons import InlineButtonsData
from models.medias_model import MediaModel
from settings.client import client
from settings.database import SessionLocal, UserModel
from settings.config import REDIS_DB, REDIS_HOST, REDIS_PORT, REDIS_PASSWORD, QUEUE_NAME, BOT_USERNAME, BOT_NAME
from settings.logger import setup_logger
from functions.translator import _, with_user_language, with_language, DEFAULT_LANGUAGE

logger = setup_logger(__name__)

# ---------------- Redis Config ------------------
redis = Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=REDIS_DB,
    password=REDIS_PASSWORD
)
download_tasks_queue = Queue(name=QUEUE_NAME, connection=redis)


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

        message = await event.get_message()

        if not (message.media and isinstance(message.media, MessageMediaDocument)):
            return

        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            user_lang = user.language_code if user and user.language_code else DEFAULT_LANGUAGE
        
        with with_language(lang=user_lang):
            wait_message = await event.reply(_("AUDIO_EXTRACTION_STARTED"))

        download_tasks_queue.enqueue(
            extract_audio,
            sender_id=event.sender_id,
            chat_id=event.chat_id,
            language_code=user_lang,
            message_id=event.message_id,
            wait_message_id=wait_message.id
        )
                        

    except Exception as e:
        print('error in extract_audio_callback :', e)
    
    finally:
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

        with SessionLocal() as session:

            medias_saved = session.query(MediaModel).filter_by(url=url).all()
            
            if medias_saved:
                logger.info(f"Media already saved for URL: {url}")
            
                for media in medias_saved:
                    get_media = await client.get_messages(PeerChannel(media.channel_id), ids=media.post_id)
            
                    if not get_media:
            
                        for media in medias_saved:
                            session.delete(media)
            
                        session.commit()
                        logger.info(f"Deleted invalid media records for URL: {url}")
                        break

                    await client.send_message(event.chat_id, message=get_media, reply_to=event.id)
            
                else:
                    logger.info(f"All saved medias sent for URL: {url}")
                    return

            
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            language_code = user.language_code if user and user.language_code else None

        with with_language(lang=language_code):
            wait_message = await event.reply(_("PLEASE_WAIT"))
        
        if isinstance(downloader, YouTubeDownloader):
            # If the downloader is YouTubeDownloader, enqueue youtube_get_media_info_task
            download_tasks_queue.enqueue(
                youtube_get_media_info_task,
                url=url,
                sender_id=event.sender_id,
                wait_message_id=wait_message.id,
                reply_to_message_id=event.id,
                lang_code=language_code if language_code else DEFAULT_LANGUAGE,
            )
            logger.info(f"Enqueuing YouTube media info task for URL: {url} and sender_id: {event.sender_id}")

            return
        
        # For other downloaders, enqueue the standard download_task
        download_tasks_queue.enqueue(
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
        raise StopPropagation


# endregion
