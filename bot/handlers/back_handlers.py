# region imports

from telethon.events import CallbackQuery, StopPropagation
from buttons.inline_buttons import InlineButtons, InlineButtonsData
from functions.filters_functions import set_filter
from settings.client import client
from settings.database import SessionLocal
from models.user_model import UserModel
from functions.translator import get_translation

# endregion


# region CallBackQuery Handlers

# CallbackQuery handler, back to admin panel
@client.on(event=CallbackQuery(data=InlineButtonsData.BACK_TO_ADMIN, func=lambda e: set_filter(e, is_admin=True)))
async def back_to_admin_panel(event: CallbackQuery.Event) -> None:
    try:
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            lang_func = get_translation(lang=user.language_code).gettext

        await event.edit(
            text=lang_func("BACKED"),
            buttons=InlineButtons.admin_panel(lang_func)
        )

    finally:
        raise StopPropagation


# CallbackQuery handler, back to admin settings
@client.on(event=CallbackQuery(data=InlineButtonsData.BACK_TO_ADMIN_SETTING, func=lambda e: set_filter(e, is_admin=True)))
async def back_to_admin_setting(event: CallbackQuery.Event) -> None:
    try:
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            lang_func = get_translation(lang=user.language_code).gettext

        await event.edit(
            text=lang_func("BACKED"),
            buttons=InlineButtons.admin_setting(lang_func)
        )

    finally:
        raise StopPropagation


# CallbackQuery handler, back to bot settings
@client.on(event=CallbackQuery(data=InlineButtonsData.BACK_TO_CONFIGS_SETTING, func=lambda e: set_filter(e, is_admin=True)))
async def back_to_bot_setting(event: CallbackQuery.Event) -> None:
    try:
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            lang_func = get_translation(lang=user.language_code).gettext

        await event.edit(
            text=lang_func("BACKED"),
            buttons=InlineButtons.configs_panel(lang_func)
        )

    finally:
        raise StopPropagation

# endregion
