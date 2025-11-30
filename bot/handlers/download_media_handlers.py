import re
from rq import Queue
from redis import Redis
from telethon.events import NewMessage, StopPropagation
from telethon.custom import Message
from telethon.errors import UserBlockedError, UserIsBlockedError
from telethon.tl.functions.messages import SendReactionRequest
from telethon.tl.types import ReactionEmoji, PeerChannel
from functions.filters_functions import set_filter
from functions.check_user import check_join
from functions.download_task import download_task
from models.medias_model import MediaModel
from settings.client import client
from settings.database import SessionLocal, UserModel
from settings.config import REDIS_DB, REDIS_HOST, REDIS_PORT, REDIS_PASSWORD
from functions.translator import _, with_language, with_user_language

# ---------------- Redis Config ------------------
redis = Redis(host=REDIS_HOST,
              port=REDIS_PORT,
              db=REDIS_DB,
              password=REDIS_PASSWORD)
download_tasks_queue = Queue(name="downloads_tasks", connection=redis)

# region NewMessage Handlers


@client.on(event=NewMessage(
    incoming=True,
    func=lambda e: set_filter(e, is_private_chat=True, is_group_chat=True) and e.message.message,
    pattern=r".*"
))
async def download_media(event: Message) -> None:
    try:

        job = None
        wait_message = None

        if not re.match(
            r"^(https?:\/\/)?(www\.)?(instagram\.com\/.+|((m|on)\.)?soundcloud\.com\/[^\s]+|(vm|vt)\.tiktok\.com\/.*|tiktok\.com\/.*|pinterest\.com\/[^\s]+|pin\.it\/[\w]+|(twitter\.com|x\.com)\/[A-Za-z0-9_\/]+|youtu\.be\/.+|youtube\.com\/.+)",
            event.message.message
        ):
            
            
            if event.is_private:
                with with_user_language(event.sender_id):
                    await event.reply(_("SEND_PLATFORM_URL"))
            return

        with SessionLocal() as session:

            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            language_code = user.language_code if user else None

            with with_language(language_code):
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
                for media in medias_saved:
                    get_media = await client.get_messages(PeerChannel(
                        media.channel_id),
                                                          ids=media.post_id)
                    if not get_media:
                        for media in medias_saved:
                            session.delete(media)
                        session.commit()
                        break
                    await client.send_message(event.chat_id,
                                              message=get_media,
                                              reply_to=event.id)
                else:
                    return

        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(
                user_id=event.sender_id).first()
            language_code = user.language_code if user else None
            with with_language(language_code):
                wait_message = await event.reply(_("PLEASE_WAIT"))
                job = download_tasks_queue.enqueue(
                    download_task,
                    sender_id=event.sender_id,
                    chat_id=event.chat_id,
                    url=url,
                    reply_to_message_id=event.id,
                    wait_message_id=wait_message.id,
                    language_code=language_code)

    except (UserBlockedError, UserIsBlockedError):
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(
                user_id=event.sender_id).first()
            language_code = user.language_code if user else None
            with with_language(language_code):
                await event.reply(_("PLEASE_START_BOT"))
        return
    except Exception as e:
        print('Download Media Handler Error:', e)
        return
    finally:
        raise StopPropagation


# endregion
