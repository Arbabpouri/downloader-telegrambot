from telethon import Button
from buttons.inline_buttons import InlineButtons
from models.channel_model import ChannelModel
from functions.translator import _


class UrlButtonString:
    SUPPORT_CHANNEL_URL_BUTTON = _("SUPPORT_CHANNEL_URL_BUTTON")


class UrlButtons:
    

    @staticmethod
    async def support_channel(support_channel_url: str, lang_func):
                
        return (
            (
                Button.url(text=lang_func("SUPPORT_CHANNEL_URL_BUTTON"), url=support_channel_url),
            ),
        )
    

    @staticmethod
    async def channels_locked(channels: list[ChannelModel], lang_func):
                
        buttons = []

        for channel in channels:
            
            buttons.append(
                (
                    Button.url(text=channel.channel_name, url=channel.channel_url),
                )
            )

        buttons.append(
            (
                InlineButtons.check_joined_channel(lang_func)
            )
        )

        return buttons
