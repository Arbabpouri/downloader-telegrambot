# region imports

from telethon.events import CallbackQuery, StopPropagation
from buttons.inline_buttons import InlineButtons, InlineButtonsData
from settings.strings import BACKED
from functions.filters_functions import set_filter
from settings.client import client

# endregion


# region CallBackQuery Handlers

# CallbackQuery handler, back to admin panel
@client.on(event=CallbackQuery(data=InlineButtonsData.BACK_TO_ADMIN, func=lambda e: set_filter(e, is_admin=True)))
async def back_to_admin_panel(event: CallbackQuery.Event) -> None:
    
    try:
    
        await event.edit(BACKED, buttons=InlineButtons.ADMIN_PANEL)
    
    finally:
        raise StopPropagation
    
    
# CallbackQuery handler, back to admin settings
@client.on(event=CallbackQuery(data=InlineButtonsData.BACK_TO_ADMIN_SETTING, func=lambda e: set_filter(e, is_admin=True)))
async def back_to_admin_setting(event: CallbackQuery.Event) -> None:
    
    try:
    
        await event.edit(BACKED, buttons=InlineButtons.ADMIN_SETTING)
    
    finally:
        raise StopPropagation
    

# CallbackQuery handler, back to bot settings
@client.on(event=CallbackQuery(data=InlineButtonsData.BACK_TO_CONFIGS_SETTING, func=lambda e: set_filter(e, is_admin=True)))
async def back_to_bot_setting(event: CallbackQuery.Event) -> None:
    
    try:
    
        await event.edit(BACKED, buttons=InlineButtons.CONFIGS_PANEL)
    
    finally:
        raise StopPropagation
    

# endregion
