# region imports
from telethon.events import NewMessage, StopPropagation
from telethon.custom import Message
from bot.functions.filters_functions import set_filter
from bot.buttons.inline_buttons import InlineButtons
from bot.buttons.url_buttons import UrlButtons
from bot.buttons.commands import Commands
from bot.settings.client import client
from bot.functions.translator import _, with_user_language
# endregion


@client.on(NewMessage(incoming=True, func=lambda e: set_filter(e)))
async def show_setting(event: Message) -> None:
    try:
        with with_user_language(event.sender_id):
            text = str(event.message.message)
            if text == Commands.CHANGE_COUNTRY_SETTING or text == _(
                    "CHANGE_COUNTRY_SETTING"):
                await client.send_message(
                    event.chat_id,
                    _("SHOW_REGION"),
                    buttons=InlineButtons.select_county())
                raise StopPropagation
    except StopPropagation:
        raise
    except Exception as e:
        print(e)


@client.on(NewMessage(incoming=True, func=lambda e: set_filter(e)))
async def add_to_group(event: Message) -> None:
    try:
        with with_user_language(event.sender_id):
            text = str(event.message.message)
            if text == _("ADD_BOT_TO_GROUP"):
                await client.send_message(event.chat_id,
                                          _("ADD_TO_GROUP_HELP"),
                                          buttons=UrlButtons.add_to_group())
                raise StopPropagation
    except StopPropagation:
        raise
    except Exception as e:
        print(e)
