import re
from rq import Queue
from redis import Redis
from telethon.events import NewMessage, StopPropagation, CallbackQuery
from telethon.custom import Message
from telethon.errors import UserBlockedError, UserIsBlockedError
from telethon.tl.functions.messages import SendReactionRequest
from telethon.tl.types import ReactionEmoji, PeerChannel
from functions.filters_functions import set_filter
from functions.check_user import check_join
from functions.download_task import download_task
from buttons.inline_buttons import InlineButtons, InlineButtonsData
from models.medias_model import MediaModel
from settings.client import client
from settings.database import SessionLocal, UserModel
from settings.config import REDIS_DB, REDIS_HOST, REDIS_PORT, REDIS_PASSWORD, QUEUE_NAME, BOT_USERNAME, BOT_NAME
from functions.translator import _, with_user_language, with_language, DEFAULT_LANGUAGE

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
        media_id: str = data.split('_')[-1]

        if not media_id.isdigit():
            return
        
        media_id = int(media_id)
        
        with SessionLocal() as session:
            media = session.query(MediaModel).filter_by(id=media_id).first()

            await event.delete()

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
                    await event.respond(caption[i:i+LIMIT_CHAR])

    except Exception as e:
        print('error in get_media_caption :', e)
    
    finally:
        raise StopPropagation()


# endregion

# region NewMessage Handlers


@client.on(event=NewMessage(incoming=True, func=lambda e: set_filter(e, is_private_chat=True, is_group_chat=True) and e.message.message, pattern=r".*"))
async def download_media(event: Message) -> None:
    try:

        wait_message = None

        if not re.match(
            r"^(https?:\/\/)?(www\.)?(instagram\.com\/.+|((m|on)\.)?soundcloud\.com\/[^\s]+|(vm|vt)\.tiktok\.com\/.*|tiktok\.com\/.*|pinterest\.com\/[^\s]+|pin\.it\/[\w]+|(twitter\.com|x\.com)\/[A-Za-z0-9_\/]+|youtu\.be\/.+|youtube\.com\/.+)",
            event.message.message
        ):

            if event.is_private:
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

        await client(
            SendReactionRequest(peer=event.chat_id, msg_id=event.id, big=True, reaction=[ReactionEmoji('🫡')]))

        url = event.message.message

        with SessionLocal() as session:

            medias_saved = session.query(MediaModel).filter_by(url=url).all()
            
            if medias_saved:

                media_id_for_get_caption = None
            
                for media in medias_saved:
                    get_media = await client.get_messages(PeerChannel(media.channel_id), ids=media.post_id)
            
                    if not get_media:
            
                        for media in medias_saved:
                            session.delete(media)
            
                        session.commit()
                        break

                    await client.send_message(event.chat_id, message=get_media, reply_to=event.id)
                    
                    if media.media_title or media.media_caption:
                        media_id_for_get_caption = media.id
            
                else:
                    if media_id_for_get_caption:
                        user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
                        lang = user.language_code if user and user.language_code else DEFAULT_LANGUAGE
                        with with_language(lang=lang):
                            await event.reply(
                                _("GET_MEDIA_CAPTION"), 
                                buttons=InlineButtons.get_media_caption(media_id=media_id_for_get_caption),
                            )
                    return

        with with_user_language(event.sender_id):

            with SessionLocal() as session:
            
                user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
                language_code = user.language_code if user else None
                wait_message = await event.reply(_("PLEASE_WAIT"))
                download_tasks_queue.enqueue(
                    download_task,
                    sender_id=event.sender_id,
                    chat_id=event.chat_id,
                    url=url,
                    reply_to_message_id=event.id,
                    wait_message_id=wait_message.id,
                    language_code=language_code
                )

    except (UserBlockedError, UserIsBlockedError):
        with with_user_language(event.sender_id):
            await event.reply(_("PLEASE_START_BOT"))
        return
    except Exception as e:
        print('Download Media Handler Error:', e)
        return
    finally:
        raise StopPropagation


# endregion
