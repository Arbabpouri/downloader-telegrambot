# region imports
from telethon.events import NewMessage, CallbackQuery, StopPropagation
from telethon.custom import Message
from functions.step_functions import Parts, set_step, delete_step
from functions.filters_functions import set_filter
from buttons.inline_buttons import InlineButtons, InlineButtonsData
from settings.client import client
from settings.database import SessionLocal
from models.config_model import ConfigsModel
from models.user_model import UserModel
from settings.config import ConfigVariableChangable
from functions.translator import get_translation
# endregion

# region CallBackQuery Handlers

@client.on(event=CallbackQuery(data=InlineButtonsData.CHANGE_CONFIGS, func=lambda e: set_filter(e, is_admin=True)))
async def config_settings_panel(event: CallbackQuery.Event) -> None:
    try:
        lang_func = get_translation(user_id=event.sender_id).gettext
        await event.edit(lang_func("SELECT"), buttons=InlineButtons.configs_panel(lang_func))
    finally:
        raise StopPropagation

@client.on(event=CallbackQuery(data=InlineButtonsData.CHANGE_MESSAGE_TO_SUPPORT_TEXT, func=lambda e: set_filter(e, is_admin=True)))
async def change_message_to_support_set_step(event: CallbackQuery.Event) -> None:
    try:
        set_step(user_id=event.sender_id, step=Parts.CHANGE_MESSAGE_TO_SUPPORT)
        lang_func = get_translation(user_id=event.sender_id).gettext
        await event.edit(lang_func("ENTER_TEXT"), buttons=InlineButtons.cancel_admin(lang_func))
    finally:
        raise StopPropagation

# endregion

# region NewMessageHandlers

@client.on(event=NewMessage(incoming=True, pattern=r"^(?:https://telegram\.me/|https://t\.me/|t\.me/|telegram\.me/|@)[A-Za-z0-9_+]+", func=lambda e: set_filter(e, is_admin=True, user_step=Parts.CHANGE_SUPPORT_CHANNEL)))
async def set_support_channel(event: Message) -> None:

    try:
        text = str(event.message.message)
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            lang_func = get_translation(lang=user.language_code).gettext
            config = session.query(ConfigsModel).first()
            config.support_channel_url = text
            ConfigVariableChangable.SUPPORT_CHANNEL_URL = text
            session.commit()
        await event.reply(lang_func("UPDATED"), buttons=InlineButtons.configs_panel(lang_func))
    except:
        await event.reply(lang_func("ERROR"), buttons=InlineButtons.configs_panel(lang_func))
    finally:
        delete_step(user_id=event.sender_id)
        raise StopPropagation

# endregion
