# region imports
from telethon.events import NewMessage, CallbackQuery, StopPropagation
from telethon.custom import Message
from telethon.types import MessageMediaDocument
from bot.models.user_model import UserModel
from bot.models.youtube_cookie_model import YouTubeCookie
from bot.settings.database import SessionLocal
from bot.functions.step_functions import Parts, set_step, delete_step
from bot.functions.filters_functions import set_filter
from bot.buttons.inline_buttons import InlineButtons, InlineButtonsData, BackToEnum
from bot.buttons.commands import Commands
from bot.functions.translator import _, with_user_language
from bot.settings.client import client
# endregion

# region CallBackQuery Handlers


@client.on(event=CallbackQuery(data=InlineButtonsData.ADMIN_SETTING_PANEL,
                               func=lambda e: set_filter(e, is_admin=True)))
async def admin_settings_panel(event: CallbackQuery.Event) -> None:
    try:
        with with_user_language(event.sender_id):
            await event.edit(_("SELECT"),
                             buttons=InlineButtons.admin_setting())
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.SHOW_ADMINS,
                               func=lambda e: set_filter(e, is_admin=True)))
async def show_admins(event: CallbackQuery.Event) -> None:
    try:
        with with_user_language(event.sender_id):
            with SessionLocal() as session:
                admins = session.query(UserModel).filter_by(
                    is_admin=True).all()
                show_admins_text = _("SHOW_ADMINS")
                show_admins_text += "\n\n"
                for admin in admins:
                    show_admins_text += f"<i>{admin.user_id}</i>\n"
                await event.edit(show_admins_text,
                                 buttons=InlineButtons.back_to(
                                     BackToEnum.ADMIN_SETTING),
                                 parse_mode='html')
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.ADD_ADMIN,
                               func=lambda e: set_filter(e, is_admin=True)))
async def add_admin_set_step(event: CallbackQuery.Event) -> None:
    try:
        with with_user_language(event.sender_id):
            set_step(user_id=event.sender_id, step=Parts.ADD_ADMIN)
            await event.edit(_("ENTER_USER_ID"),
                             buttons=InlineButtons.cancel_admin())
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.DELETE_ADMIN,
                               func=lambda e: set_filter(e, is_admin=True)))
async def remove_admin_set_step(event: CallbackQuery.Event) -> None:
    try:
        with with_user_language(event.sender_id):
            set_step(user_id=event.sender_id, step=Parts.DELETE_ADMIN)
            await event.edit(_("ENTER_USER_ID"),
                             buttons=InlineButtons.cancel_admin())
    finally:
        raise StopPropagation


# endregion

# region NewMessage Handlers


@client.on(event=NewMessage(incoming=True,
                            pattern=Commands.ADMIN,
                            func=lambda e: set_filter(e, is_admin=True)))
async def open_admin_panel(event: Message) -> None:
    try:
        with with_user_language(event.sender_id):
            await event.reply(_("ADMIN_PANEL"),
                              buttons=InlineButtons.admin_panel())
    finally:
        raise StopPropagation


@client.on(event=NewMessage(
    incoming=True,
    pattern=r"^[0-9]*$",
    func=lambda e: set_filter(e, is_admin=True, user_step=Parts.ADD_ADMIN)))
async def new_admin(event: Message) -> None:
    try:
        with with_user_language(event.sender_id):
            user_id = int(event.message.message)
            with SessionLocal() as session:
                user = session.query(UserModel).filter_by(
                    user_id=user_id).first()
                if user:
                    user.is_admin = True
                    delete_step(user_id=event.sender_id)
                    await event.reply(_("ADDED"),
                                      buttons=InlineButtons.admin_setting())
                    session.commit()
                    return
                await event.reply(_("USER_NOT_EXIST"),
                                  buttons=InlineButtons.cancel_admin())
    finally:
        raise StopPropagation


@client.on(event=NewMessage(
    incoming=True,
    pattern=r"^[0-9]*$",
    func=lambda e: set_filter(e, is_admin=True, user_step=Parts.DELETE_ADMIN)))
async def delete_admin(event: Message) -> None:
    try:
        with with_user_language(event.sender_id):
            user_id = int(event.message.message)
            with SessionLocal() as session:
                user = session.query(UserModel).filter_by(
                    user_id=user_id).first()
                if user:
                    user.is_admin = False
                    delete_step(user_id=event.sender_id)
                    await event.reply(_("DELETED"),
                                      buttons=InlineButtons.admin_setting())
                    session.commit()
                    return
                await event.reply(_("USER_NOT_EXIST"),
                                  buttons=InlineButtons.cancel_admin())
    finally:
        raise StopPropagation


@client.on(event=NewMessage(incoming=True,
                            pattern=fr"^{Commands.ADD_COOKIE}$",
                            func=lambda e: set_filter(e, is_admin=True)))
async def add_cookie_command(event: Message) -> None:
    try:

        if not event.message.media or not isinstance(event.message.media,
                                                     MessageMediaDocument):
            await event.reply(_("NO_FILE_ATTACHED_OR_INVALID"))
            return

        file = await event.message.download_media(file=bytes)
        if not file:
            await event.reply(_("FAILED_TO_DOWNLOAD_FILE"))
            return

        if not event.message.file.name.endswith(".txt"):
            await event.reply(_("INVALID_FILE_TYPE"))
            return

        cookie_text = file.decode("utf-8")

        with with_user_language(event.sender_id):
            with SessionLocal() as session:
                config = session.query(YouTubeCookie).first()
                if not config:
                    config = YouTubeCookie(youtube_cookie=cookie_text)
                    session.add(config)
                else:
                    config.youtube_cookie = cookie_text
                session.commit()
            await event.reply(_("ADDED"), buttons=InlineButtons.admin_panel())
    except Exception as e:
        print(e)
    finally:
        raise StopPropagation


# endregion
