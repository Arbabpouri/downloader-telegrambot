from telethon.events import NewMessage, CallbackQuery, StopPropagation
from telethon.custom import Message
from buttons.inline_buttons import InlineButtonsData
from buttons.commands import Commands
from settings.strings import StringsVariableChangable
from settings.client import client
from functions.check_user import check_user
from functions.step_functions import delete_step
from functions.filters_functions import set_filter


# CallbackQuery handler, show send message panel
@client.on(event=CallbackQuery(func=lambda e: set_filter(e)))
async def check_user_inline(event: CallbackQuery.Event) -> None:
    
    data = str(event.data.decode())

    if data == InlineButtonsData.JOINED_IN_CHANNEL.decode():
        await event.delete()
    
    if not await check_user(event.sender_id):
        raise StopPropagation
    
    if data == InlineButtonsData.JOINED_IN_CHANNEL.decode():
        await event.respond(StringsVariableChangable.START_MENU)
        raise StopPropagation
            

# NewMessage handler, show send message panel
@client.on(event=NewMessage(incoming=True, func=lambda e: set_filter(e) or e.message.message == Commands.START))
async def check_user_text(event: Message) -> None:
    
    text = str(event.message.message)
        
    if not await check_user(event.sender_id):
        raise StopPropagation
    
    if text == Commands.START:
        delete_step(event.sender_id)
        await event.respond(StringsVariableChangable.START_MENU)
        raise StopPropagation
            