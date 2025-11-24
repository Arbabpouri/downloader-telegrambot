from rq import Queue
from redis import Redis
from telethon.events import NewMessage, StopPropagation
from telethon.custom import Message
from telethon.errors import UserBlockedError, UserIsBlockedError
from functions.filters_functions import set_filter
from functions.check_user import check_join
from functions.download_task import download_task
from settings.strings import PLEASE_START_BOT
from settings.client import client
from settings.database import SessionLocal, UserModel
from settings.config import REDIS_DB, REDIS_HOST, REDIS_PORT, REDIS_PASSWORD


# ---------------- Redis Config ------------------
redis = Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=REDIS_DB,
    password=REDIS_PASSWORD
)
download_tasks_queue = Queue(
    name="downloads_tasks",
    connection=redis
)


# region NewMessage Handlers

@client.on(event=NewMessage(incoming=True, func=lambda e: set_filter(e, is_private_chat=True, is_group_chat=True), pattern=r"(http(s)?:\/\/)?(www\.)?"))
async def download_media(event: Message) -> None:

    try:

        if event.is_group:
            with SessionLocal() as session:
                user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
                if user:
                    if not await check_join(event.sender_id, send_message=True):
                        return
                else:
                    await event.reply(PLEASE_START_BOT)
                    return
                
        download_tasks_queue.enqueue(
            download_task,
            sender_id=event.sender_id,
            chat_id=event.chat_id,
            url=event.message.message,
            reply_to_message_id=event.id,
        )

    except (UserBlockedError, UserIsBlockedError):
        await event.reply(PLEASE_START_BOT)
        return
    
    except Exception as e:
        print(e)
        return

    finally:
        raise StopPropagation
        
# endregion
