# region imports

from telethon.events import CallbackQuery, NewMessage, StopPropagation
from telethon.custom import Message
from buttons.inline_buttons import InlineButtons, InlineButtonsData
from buttons.commands import Commands
from buttons.url_buttons import UrlButtons
from functions.filters_functions import set_filter
from settings.strings import CONTACT_US, StringsVariableChangable
from settings.config import ConfigVariableChangable
from settings.client import client

# endregion


# region CallBackQuery Handlers

# CallBackQuery Handler, send support username
@client.on(event=CallbackQuery(data=InlineButtonsData.MESSAGE_TO_SUPPORT_CONFIRM_RULES, func=lambda e: set_filter(e)))
async def send_support_username(event: CallbackQuery.Event) -> None:
    
    try:
        
        await event.edit(CONTACT_US, buttons=UrlButtons.CONTACT_US)
    
    finally:
        raise StopPropagation


# endregion

# region NewMessage Handlers

# NewMessage handler, send rules
@client.on(event=NewMessage(incoming=True, pattern=fr"({Commands.RULES})", func=lambda e: set_filter(e)))
async def rules(event: Message) -> None:
    
    try:
        
        await event.reply(StringsVariableChangable.RULES)
    
    finally:
        raise StopPropagation
    
    
# NewMessage handler, send help text
@client.on(event=NewMessage(incoming=True, pattern=fr"({Commands.HELP})", func=lambda e: set_filter(e)))
async def help(event: Message) -> None:
    
    try:
        await event.reply(StringsVariableChangable.HELP, buttons=await UrlButtons.support_channel(ConfigVariableChangable.SUPPORT_CHANNEL_URL))
    
    finally:
        raise StopPropagation
    

# NewMessage handler, send support 
@client.on(event=NewMessage(incoming=True, pattern=fr"({Commands.CONTACT_US})", func=lambda e: set_filter(e)))
async def contact_us(event: Message) -> None:
    
    try:
        await event.reply(StringsVariableChangable.MESSAGE_TO_SUPPORT_TEXT, buttons=InlineButtons.MESSAGE_TO_SUPPORT)
    
    finally:
        raise StopPropagation
    

# endregion
