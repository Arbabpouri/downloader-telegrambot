from telethon import Button
from bot.buttons.inline_buttons import InlineButtons
from bot.models.channel_model import ChannelModel
from bot.settings.config import BOT_USERNAME
from bot.functions.translator import _


class UrlButtons:
    

    @staticmethod
    async def channels_locked(channels: list[ChannelModel]):
                
        buttons = []

        for channel in channels:
            
            buttons.append(
                (
                    Button.url(text=channel.channel_name, url=channel.channel_url),
                )
            )

        buttons.append(
            (
                InlineButtons.check_joined_channel()
            )
        )

        return buttons

    @staticmethod
    def add_to_group():
        return (
            (
                Button.url(_("ADD_TO_GROUP_BUTTON_TEXT"), url=f"https://t.me/{BOT_USERNAME}?startgroup=add")
            )
        )
