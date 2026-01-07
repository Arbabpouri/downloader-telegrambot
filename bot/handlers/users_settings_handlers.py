# region imports
from telethon.events import NewMessage, CallbackQuery, StopPropagation
from telethon.custom import Message
from functions.step_functions import Parts, set_step, delete_step
from functions.filters_functions import set_filter
from buttons.inline_buttons import InlineButtons, InlineButtonsData
from settings.client import client
from settings.database import SessionLocal
from settings.logger import setup_logger
from models.user_model import UserModel
from functions.translator import _, with_user_language
# endregion

logger = setup_logger(__name__)

# region CallbackQuery Handlers


@client.on(event=CallbackQuery(data=InlineButtonsData.USER_SETTING_PANEL, func=lambda e: set_filter(e, is_admin=True)))
async def user_panel(event: CallbackQuery.Event) -> None:
    try:
        with with_user_language(event.sender_id):
            await event.edit(_("SELECT"), buttons=InlineButtons.user_setting())
    except Exception as e:
        logger.exception("error in open user panel for admin", exc_info=e)
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.BAN_USER, func=lambda e: set_filter(e, is_admin=True)))
async def ban_user_set_step(event: CallbackQuery.Event) -> None:
    try:
        with with_user_language(event.sender_id):
            set_step(user_id=event.sender_id, step=Parts.BAN_USER)
            await event.edit(_("ENTER_USER_ID"), buttons=InlineButtons.cancel_admin())
    except Exception as e:
        logger.exception("error in ban user set step", exc_info=e)
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.UNBAN_USER, func=lambda e: set_filter(e, is_admin=True)))
async def unban_user_set_step(event: CallbackQuery.Event) -> None:
    try:
        with with_user_language(event.sender_id):
            set_step(user_id=event.sender_id, step=Parts.UNBAN_USER)
            await event.edit(_("ENTER_USER_ID"), buttons=InlineButtons.cancel_admin())
    except Exception as e:
        logger.exception("error in unban user set step", exc_info=e)
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.SHOW_USER_INFO, func=lambda e: set_filter(e, is_admin=True)))
async def show_user_info_set_step(event: CallbackQuery.Event) -> None:
    try:
        with with_user_language(event.sender_id):
            set_step(user_id=event.sender_id, step=Parts.SHOW_USER_INFO)
            await event.edit(_("ENTER_USER_ID"), buttons=InlineButtons.cancel_admin())
    except Exception as e:
        logger.exception("error in show user info", exc_info=e)
    finally:
        raise StopPropagation


# endregion

# region NewMessage Handlers


@client.on(event=NewMessage(
    incoming=True,
    pattern=r"^[0-9]*$",
    func=lambda e: set_filter(e, is_admin=True, user_step=Parts.BAN_USER))
)
async def ban_user_from_bot(event: Message) -> None:

    try:
        with with_user_language(event.sender_id):
            user_id = int(event.message.message)
            with SessionLocal() as session:
                user = session.query(UserModel).filter_by(user_id=user_id).first()
                if user:
                    user.is_ban = True
                    session.commit()
                    await event.reply(_("UPDATED"), buttons=InlineButtons.user_setting())
                    delete_step(user_id=event.sender_id)
                else:
                    await event.reply(_("USER_NOT_EXIST"), buttons=InlineButtons.cancel_admin())
    except Exception as e:
        logger.exception("error in ban user", exc_info=e)
    finally:
        raise StopPropagation


@client.on(event=NewMessage(
    incoming=True,
    pattern=r"^[0-9]*$",
    func=lambda e: set_filter(e, is_admin=True, user_step=Parts.UNBAN_USER)))
async def unban_user_from_bot(event: Message) -> None:

    try:
        with with_user_language(event.sender_id):
            user_id = int(event.message.message)
            with SessionLocal() as session:
                user = session.query(UserModel).filter_by(user_id=user_id).first()
                if user:
                    user.is_ban = False
                    session.commit()
                    await event.reply(_("UPDATED"), buttons=InlineButtons.user_setting())
                    delete_step(user_id=event.sender_id)
                else:
                    await event.reply(_("USER_NOT_EXIST"), buttons=InlineButtons.cancel_admin())
    except Exception as e:
        logger.exception("error in unban user", exc_info=e)
    finally:
        raise StopPropagation


@client.on(event=NewMessage(incoming=True,
    pattern=r"^[0-9]*$",
    func=lambda e: set_filter(e, is_admin=True, user_step=Parts.SHOW_USER_INFO))
)
async def get_user_info(event: Message) -> None:

    try:
        with with_user_language(event.sender_id):
            user_id = int(event.message.message)
            with SessionLocal() as session:
                user = session.query(UserModel).filter_by(user_id=user_id).first()
                if user:
                    text = _("USER_INFO").format(
                        user_id=user_id,
                        is_ban=user.is_ban,
                        is_admin=user.is_admin,
                        joined_time=user.joined_datetime)
                    await event.reply(text, buttons=InlineButtons.user_setting())
                    delete_step(user_id=event.sender_id)
                else:
                    await event.reply(_("USER_NOT_EXIST"), buttons=InlineButtons.cancel_admin())
    except Exception as e:
        logger.exception("error in get user info and send to admin", exc_info=e)
    finally:
        raise StopPropagation


# endregion
