# region imports
from telethon.events import CallbackQuery, StopPropagation
from bot.functions.step_functions import delete_step
from bot.buttons.inline_buttons import InlineButtons, InlineButtonsData
from bot.functions.translator import _, with_user_language
from bot.settings.client import client
# endregion

# region CallBackQuery Handlers


@client.on(event=CallbackQuery(data=InlineButtonsData.CANCEL_USER))
async def cancel_user_inline(event: CallbackQuery.Event) -> None:
    try:
        with with_user_language(event.sender_id):
            try:
                await event.reply(_("CANCELED"))
            except:
                await event.reply(_("ERROR"))
    finally:
        delete_step(event.sender_id)
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.CANCEL_ADMIN))
async def cancel_admin_inline(event: CallbackQuery.Event) -> None:
    try:
        with with_user_language(event.sender_id):
            try:
                await event.edit(_("CANCELED"),
                                 buttons=InlineButtons.admin_panel())
            except:
                await event.edit(_("ERROR"),
                                 buttons=InlineButtons.admin_panel())
    finally:
        delete_step(event.sender_id)
        raise StopPropagation


# endregion
