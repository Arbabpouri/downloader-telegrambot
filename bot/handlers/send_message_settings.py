# region imports
from telethon.events import NewMessage, CallbackQuery, StopPropagation
from telethon.custom import Message
from telethon.types import PeerUser
from telethon.errors import FloodWaitError
import asyncio
from bot.functions.step_functions import Parts, set_step, delete_step, get_user_step
from bot.functions.filters_functions import set_filter
from bot.buttons.inline_buttons import InlineButtons, InlineButtonsData
from bot.settings.client import client
from bot.settings.database import SessionLocal
from bot.models.user_model import UserModel
from bot.functions.translator import _, with_user_language
# endregion

# region CallbackQuery Handlers


@client.on(event=CallbackQuery(data=InlineButtonsData.SEND_PANEL,
                               func=lambda e: set_filter(e, is_admin=True)))
async def send_panel(event: CallbackQuery.Event) -> None:
    try:
        with with_user_language(event.sender_id):
            await event.edit(_("SELECT"), buttons=InlineButtons.send_panel())
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.SEND_TO_USERS,
                               func=lambda e: set_filter(e, is_admin=True)))
async def send_to_users_set_step(event: CallbackQuery.Event) -> None:
    try:
        with with_user_language(event.sender_id):
            set_step(user_id=event.sender_id, step=Parts.SEND_TO_USERS)
            await event.edit(_("ENTER_MESSAGE"),
                             buttons=InlineButtons.cancel_admin())
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.SEND_TO_USER,
                               func=lambda e: set_filter(e, is_admin=True)))
async def send_to_user_set_step(event: CallbackQuery.Event) -> None:
    try:
        with with_user_language(event.sender_id):
            set_step(user_id=event.sender_id, step=Parts.SEND_TO_USER)
            await event.edit(_("ENTER_USER_ID"),
                             buttons=InlineButtons.cancel_admin())
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.FORWARD_TO_USER,
                               func=lambda e: set_filter(e, is_admin=True)))
async def forward_to_user_set_step(event: CallbackQuery.Event) -> None:
    try:
        with with_user_language(event.sender_id):
            set_step(user_id=event.sender_id, step=Parts.FORWARD_TO_USER)
            await event.edit(_("ENTER_USER_ID"),
                             buttons=InlineButtons.cancel_admin())
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.FORWARD_TO_USERS,
                               func=lambda e: set_filter(e, is_admin=True)))
async def forward_to_users_set_step(event: CallbackQuery.Event) -> None:
    try:
        with with_user_language(event.sender_id):
            set_step(user_id=event.sender_id, step=Parts.FORWARD_TO_USERS)
            await event.edit(_("ENTER_USER_ID"),
                             buttons=InlineButtons.cancel_admin())
    finally:
        raise StopPropagation


# endregion

# region NewMessage Handlers


@client.on(event=NewMessage(
    incoming=True,
    func=lambda e: set_filter(e,
                              is_admin=True,
                              user_step=
                              [Parts.SEND_TO_USERS, Parts.FORWARD_TO_USERS])))
async def get_message_send_to_users(event: Message) -> None:
    try:
        with with_user_language(event.sender_id):
            func = client.send_message if get_user_step(
                event.sender_id
            ).step == Parts.SEND_TO_USERS else client.forward_messages
            delete_step(user_id=event.sender_id)
            await client.send_message(event.sender_id,
                                      _("SENDING"),
                                      buttons=InlineButtons.send_panel())

            success = 0
            with SessionLocal() as session:
                users = session.query(UserModel).all()
                for user in users:
                    try:
                        await func(PeerUser(user.user_id), event.message)
                        success += 1
                        await asyncio.sleep(0.05)
                    except FloodWaitError as e:
                        await asyncio.sleep(e.seconds + 2)
                    except Exception:
                        continue
            text = _("MESSAGE_SENDED").format(success_num=success)
            await event.reply(text)
    finally:
        raise StopPropagation


@client.on(event=NewMessage(
    incoming=True,
    pattern=r"^[0-9]*$",
    func=lambda e: set_filter(e,
                              is_admin=True,
                              user_step=
                              [Parts.SEND_TO_USER, Parts.FORWARD_TO_USER])))
async def get_user_send_to_user(event: Message) -> None:
    try:
        with with_user_language(event.sender_id):
            user_id = int(event.message.message)
            user_step = get_user_step(event.sender_id)
            with SessionLocal() as session:
                user = session.query(UserModel).filter_by(
                    user_id=user_id).first()
                if user:
                    set_step(user_id=event.sender_id,
                             step=Parts.GET_MESSAGE_SEND_TO_USER if
                             user_step.step == Parts.GET_MESSAGE_SEND_TO_USER
                             else Parts.GET_MESSAGE_FORWARD_TO_USER,
                             user_geted=user_id)
                    await event.reply(_("ENTER_MESSAGE"),
                                      buttons=InlineButtons.cancel_admin())
                else:
                    await event.reply(_("USER_NOT_EXIST"),
                                      buttons=InlineButtons.cancel_admin())
    finally:
        raise StopPropagation


@client.on(event=NewMessage(
    incoming=True,
    func=lambda e: set_filter(
        e,
        is_admin=True,
        user_step=
        [Parts.GET_MESSAGE_SEND_TO_USER, Parts.GET_MESSAGE_FORWARD_TO_USER])))
async def get_message_send_to_user(event: Message) -> None:
    try:
        with with_user_language(event.sender_id):
            try:
                user_step = get_user_step(event.sender_id)
                if user_step.step == Parts.GET_MESSAGE_SEND_TO_USER:
                    await client.send_message(
                        PeerUser(user_id=user_step.user_geted),
                        message=event.message)
                else:
                    await client.forward_messages(
                        PeerUser(user_id=user_step.user_geted),
                        messages=event.message)
                text = _("MESSAGE_SENDED").format(success_num=1)
                await event.reply(text, buttons=InlineButtons.send_panel())
            except Exception:
                await event.reply(_("NOT_SEND"),
                                  buttons=InlineButtons.send_panel())
            finally:
                delete_step(user_id=event.sender_id)
    finally:
        raise StopPropagation


# endregion
