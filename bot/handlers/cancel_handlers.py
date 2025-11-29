# region imports
from telethon.events import CallbackQuery, StopPropagation
from functions.step_functions import delete_step
from buttons.inline_buttons import InlineButtons, InlineButtonsData
from functions.translator import get_translation
from settings.client import client
# endregion

# region CallBackQuery Handlers

@client.on(event=CallbackQuery(data=InlineButtonsData.CANCEL_USER))
async def cancel_user_inline(event: CallbackQuery.Event) -> None:
    try:
        lang_func = get_translation(user_id=event.sender_id).gettext
        await event.reply(lang_func("CANCELED"))
    except:
        await event.reply(lang_func("ERROR"))
    finally:
        delete_step(event.sender_id)
        raise StopPropagation

@client.on(event=CallbackQuery(data=InlineButtonsData.CANCEL_ADMIN))
async def cancel_admin_inline(event: CallbackQuery.Event) -> None:
    try:
        lang_func = get_translation(user_id=event.sender_id).gettext
        await event.edit(lang_func("CANCELED"), buttons=InlineButtons.admin_panel(lang_func))
    except:
        await event.edit(lang_func("ERROR"), buttons=InlineButtons.admin_panel(lang_func))
    finally:
        delete_step(event.sender_id)
        raise StopPropagation

# endregion
