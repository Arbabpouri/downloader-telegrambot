from telethon import Button
from buttons.inline_buttons import InlineButtons
from models.channel_model import ChannelModel
from functions.translator import _


class UrlButtonString:
    pass


class UrlButtons:
    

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
