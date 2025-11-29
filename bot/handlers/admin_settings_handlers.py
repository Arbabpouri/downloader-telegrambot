# region imports
from telethon.events import NewMessage, CallbackQuery, StopPropagation
from telethon.custom import Message
from models.user_model import UserModel
from models.youtube_cookie_model import YouTubeCookie
from settings.database import SessionLocal
from functions.step_functions import Parts, set_step, delete_step
from functions.filters_functions import set_filter
from buttons.inline_buttons import InlineButtons, InlineButtonsData, BackToEnum
from buttons.commands import Commands
from functions.translator import get_translation
from settings.client import client
# endregion

# region CallBackQuery Handlers

@client.on(event=CallbackQuery(data=InlineButtonsData.ADMIN_SETTING_PANEL, func=lambda e: set_filter(e, is_admin=True)))
async def admin_settings_panel(event: CallbackQuery.Event) -> None:
    try:
        lang_func = get_translation(user_id=event.sender_id).gettext
        await event.edit(lang_func("SELECT"), buttons=InlineButtons.admin_setting(lang_func))
    finally:
        raise StopPropagation

@client.on(event=CallbackQuery(data=InlineButtonsData.SHOW_ADMINS, func=lambda e: set_filter(e, is_admin=True)))
async def show_admins(event: CallbackQuery.Event) -> None:
    try:

        with SessionLocal() as session:
            admins = session.query(UserModel).filter_by(is_admin=True).all()
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            lang_func = get_translation(user.language_code).gettext
            show_admins = lang_func("SHOW_ADMINS")
            show_admins += "\n\n"
            for admin in admins:
                show_admins += f"<i>{admin.user_id}</i>\n"
            await event.edit(
                lang_func(show_admins),
                buttons=InlineButtons.back_to(BackToEnum.ADMIN_SETTING, lang_func),
                parse_mode='html'
            )
    finally:
        raise StopPropagation

@client.on(event=CallbackQuery(data=InlineButtonsData.ADD_ADMIN, func=lambda e: set_filter(e, is_admin=True)))
async def add_admin_set_step(event: CallbackQuery.Event) -> None:
    try:
        lang_func = get_translation(user_id=event.sender_id).gettext
        set_step(user_id=event.sender_id, step=Parts.ADD_ADMIN)
        await event.edit(lang_func("ENTER_USER_ID"), buttons=InlineButtons.cancel_admin(lang_func))
    finally:
        raise StopPropagation

@client.on(event=CallbackQuery(data=InlineButtonsData.DELETE_ADMIN, func=lambda e: set_filter(e, is_admin=True)))
async def remove_admin_set_step(event: CallbackQuery.Event) -> None:
    try:
        lang_func = get_translation(user_id=event.sender_id).gettext
        set_step(user_id=event.sender_id, step=Parts.DELETE_ADMIN)
        await event.edit(lang_func("ENTER_USER_ID"), buttons=InlineButtons.cancel_admin(lang_func))
    finally:
        raise StopPropagation

# endregion

# region NewMessage Handlers

@client.on(event=NewMessage(incoming=True, pattern=Commands.ADMIN, func=lambda e: set_filter(e, is_admin=True)))
async def open_admin_panel(event: Message) -> None:
    try:
        lang_func = get_translation(user_id=event.sender_id).gettext
        await event.reply(lang_func("ADMIN_PANEL"), buttons=InlineButtons.admin_panel(lang_func))
    finally:
        raise StopPropagation

@client.on(event=NewMessage(incoming=True, pattern=r"^[0-9]*$", func=lambda e: set_filter(e, is_admin=True, user_step=Parts.ADD_ADMIN)))
async def new_admin(event: Message) -> None:
    try:
        
        user_id = int(event.message.message)
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=user_id).first()
            lang_func = get_translation(user.language_code).gettext
            if user:
                user.is_admin = True
                delete_step(user_id=event.sender_id)
                await event.reply(lang_func("ADDED"), buttons=InlineButtons.admin_setting(lang_func))
                session.commit()
                return
            await event.reply(lang_func("USER_NOT_EXIST"), buttons=InlineButtons.cancel_admin(lang_func))
    finally:
        raise StopPropagation

@client.on(event=NewMessage(incoming=True, pattern=r"^[0-9]*$", func=lambda e: set_filter(e, is_admin=True, user_step=Parts.DELETE_ADMIN)))
async def delete_admin(event: Message) -> None:
    try:
        
        user_id = int(event.message.message)
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=user_id).first()
            lang_func = get_translation(lang=user.language_code).gettext
            if user:
                user.is_admin = False
                delete_step(user_id=event.sender_id)
                await event.reply(lang_func("DELETED"), buttons=InlineButtons.admin_setting(lang_func))
                session.commit()
                return
            await event.reply(lang_func("USER_NOT_EXIST"), buttons=InlineButtons.cancel_admin(lang_func))
    finally:
        raise StopPropagation

@client.on(event=NewMessage(incoming=True, pattern=fr"^{Commands.ADD_COOKIE} .+", func=lambda e: set_filter(e, is_admin=True)))
async def add_cookie_command(event: Message) -> None:
    try:
        
        cookie = event.message.message.replace(f"{Commands.ADD_COOKIE} ", "", 1)
        with SessionLocal() as session:
            config = session.query(YouTubeCookie).first()
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            lang_func = get_translation(lang=user.language_code).gettext
            if not config:
                config = YouTubeCookie(youtube_cookie=cookie)
                session.add(config)
            else:
                config.youtube_cookie = cookie
            session.commit()
        await event.reply(lang_func("ADDED"), buttons=InlineButtons.admin_panel(lang_func))
    finally:
        raise StopPropagation

# endregion
