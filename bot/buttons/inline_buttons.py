from typing import Optional
from telethon import Button
from enum import IntEnum
from models import ChannelModel
from functions.translator import _, LANGUAGES, DEFAULT_LANGUAGE, SELECT_LANGUAGE


# All Inline Button Data
class InlineButtonsData:

    BOT_STATS = b"BOT_STATS"
    ADMIN_SETTING_PANEL = b"ADMIN_SETTING_PANEL"
    USER_SETTING_PANEL = b"USER_SETTING_PANEL"
    CHANNEL_PANEL = b"CHANNEL_PANEL"
    SEND_PANEL = b"SEND_PANEL"
    CHANGE_CONFIGS = b"CHANGE_CONFIGS"
    ADD_ADMIN = b"ADD_ADMIN"
    DELETE_ADMIN = b"DELETE_ADMIN"
    SHOW_ADMINS = b"SHOW_ADMIN"
    ADD_CHANNEL = b"ADD_CHANNEL"
    DELETE_CHANNEL = b"DELETE_CHANNEL_"
    SEND_TO_USER = b"SEND_TO_USER"
    SEND_TO_USERS = b"SEND_TO_USERS"
    FORWARD_TO_USER = b"FORWARD_TO_USER"
    FORWARD_TO_USERS = b"FORWARD_TO_USERS"
    BAN_USER = b"BAN_USER"
    UNBAN_USER = b"UNBAN_USER"
    SHOW_USER_INFO = b"SHOW_USER_INFO"
    JOINED_IN_CHANNEL = b"JOINED_IN_CHANNEL_"
    BACK_TO_ADMIN = b"BACK_TO_ADMIN"
    BACK_TO_ADMIN_SETTING = b"BACK_TO_ADMIN_SETTING"
    BACK_TO_CONFIGS_SETTING = b"BACK_TO_CONFIGS_SETTING"
    CANCEL_ADMIN = b"CANCEL_ADMIN"
    CANCEL_USER = b"CANCEL_USER"
    MESSAGE_TO_SUPPORT_CONFIRM_RULES = b"MESSAGE_TO_SUPPORT_CONFIRM_RULES"
    SELECT_LANGUAGE = b"SELECT_LANGUAGE_"
    SELECT_CHANNEL_REGION = b"SELECT_CHANNEL_REGION_"
    GET_MEDIA_CAPTION = b"GET_MEDIA_CAPTION_"
    EXTRACT_AUDIO = b"EXTRACT_AUDIO"
    SEELCT_QUALITY = b"SELECT_QUALITY_"

    select_quality = lambda format_id: f"{InlineButtonsData.SEELCT_QUALITY.decode()}{format_id}".encode()
    get_media_caption = lambda media_code: f"{InlineButtonsData.GET_MEDIA_CAPTION.decode()}{media_code}"
    select_channel_region = lambda lang: f"{InlineButtonsData.SELECT_CHANNEL_REGION.decode()}{lang}".encode()
    select_language = lambda lang: f"{InlineButtonsData.SELECT_LANGUAGE.decode()}{lang}".encode()
    delete_channel = lambda channel_id, channel_region: f"{InlineButtonsData.DELETE_CHANNEL.decode()}{channel_id}_{channel_region}".encode()


# all backs enum, using for InlineButtons.back_to
class BackToEnum(IntEnum):
    ADMIN_PANEL = 0
    ADMIN_SETTING = 1
    BOT_SETTINGS_PANEL = 2


# All Inline Button
class InlineButtons:

    @staticmethod
    async def channels_panel(channels: list[ChannelModel]):

        buttons = []

        for channel in channels:
            buttons.append(
                (
                    Button.inline(
                        text=_("DELETE_CHANNEL_BUTTON"), 
                        data=InlineButtonsData.delete_channel(channel_id=channel.channel_id, channel_region=channel.channel_region)
                    ),
                    Button.inline(text=channel.channel_region),
                    Button.url(text=channel.channel_name, url=channel.channel_url),
                )
            )

        buttons.append((Button.inline(text=_("ADD_CHANNEL_BUTTON"),data=InlineButtonsData.ADD_CHANNEL), ))

        buttons.append((InlineButtons.back_to(BackToEnum.ADMIN_PANEL), ))
        return buttons

    @staticmethod
    def back_to(back_to: BackToEnum):

        match (back_to):

            case BackToEnum.ADMIN_PANEL:
                text = "BACK_BUTTON"
                data = InlineButtonsData.BACK_TO_ADMIN

            case BackToEnum.ADMIN_SETTING:
                text = "BACK_BUTTON"
                data = InlineButtonsData.BACK_TO_ADMIN_SETTING

            case BackToEnum.BOT_SETTINGS_PANEL:
                text = "BACK_BUTTON"
                data = InlineButtonsData.BACK_TO_CONFIGS_SETTING

            case _:
                text = "BACK_BUTTON"
                data = None

        return Button.inline(text=_(text), data=data)

    @staticmethod
    def check_joined_channel():
        return (Button.inline(text=_("JOINED_IN_CHANNEL_BUTTON"),
                              data=InlineButtonsData.JOINED_IN_CHANNEL), )

    @staticmethod
    def admin_panel():

        return (
            (Button.inline(text=_("BOT_STATS_BUTTON"),
                           data=InlineButtonsData.BOT_STATS), ),
            (Button.inline(text=_("ADMIN_SETTING_PANEL_BUTTON"),
                           data=InlineButtonsData.ADMIN_SETTING_PANEL),
             Button.inline(text=_("USER_SETTING_PANEL_BUTTON"),
                           data=InlineButtonsData.USER_SETTING_PANEL)),
            (Button.inline(text=_("SEND_PANEL_BUTTON"),
                           data=InlineButtonsData.SEND_PANEL),
             Button.inline(text=_("CHANNEL_PANEL_BUTTON"),
                           data=InlineButtonsData.CHANNEL_PANEL)),
            (Button.inline(text=_("CHANGE_CONFIGS_BUTTON"),
                           data=InlineButtonsData.CHANGE_CONFIGS), ),
        )

    @staticmethod
    def admin_setting():

        return ((Button.inline(text=_("ADD_ADMIN_BUTTON"),
                               data=InlineButtonsData.ADD_ADMIN),
                 Button.inline(text=_("DELETE_ADMIN_BUTTON"),
                               data=InlineButtonsData.DELETE_ADMIN)),
                (Button.inline(text=_("SHOW_ADMINS_BUTTON"),
                               data=InlineButtonsData.SHOW_ADMINS), ),
                (InlineButtons.back_to(back_to=BackToEnum.ADMIN_PANEL), ))

    @staticmethod
    def user_setting():

        return ((
            Button.inline(text=_("BAN_USER_BUTTON"),
                          data=InlineButtonsData.BAN_USER),
            Button.inline(text=_("UNBAN_USER_BUTTON"),
                          data=InlineButtonsData.UNBAN_USER),
        ), (Button.inline(
            text=_("SHOW_USER_INFO_BUTTON"),
            data=InlineButtonsData.SHOW_USER_INFO), ), (
                Button.inline(text=_("INCREASE_USER_BALANCE_BUTTON"),
                              data=InlineButtonsData.INCREASE_USER_BALANCE),
                Button.inline(text=_("REDUCE_USER_BALANCE_BUTTON"),
                              data=InlineButtonsData.REDUCE_USER_BALANCE),
            ), (InlineButtons.back_to(back_to=BackToEnum.ADMIN_PANEL), ))

    @staticmethod
    def send_panel():

        return ((Button.inline(text=_("SEND_TO_USER_BUTTON"),
                               data=InlineButtonsData.SEND_TO_USER),
                 Button.inline(text=_("SEND_TO_USERS_BUTTON"),
                               data=InlineButtonsData.SEND_TO_USERS)),
                (Button.inline(text=_("FORWARD_TO_USER_BUTTON"),
                               data=InlineButtonsData.FORWARD_TO_USER),
                 Button.inline(text=_("FORWARD_TO_USERS_BUTTON"),
                               data=InlineButtonsData.FORWARD_TO_USERS)),
                (InlineButtons.back_to(back_to=BackToEnum.ADMIN_PANEL), ))

    @staticmethod
    def cancel_admin():

        return [
            Button.inline(text=_("BACK_BUTTON"),
                          data=InlineButtonsData.CANCEL_ADMIN),
        ]

    @staticmethod
    def cancel_user():

        return (Button.inline(text=_("BACK_BUTTON"),
                              data=InlineButtonsData.CANCEL_USER), )

    @staticmethod
    def message_to_support():
        return (Button.inline(
            text=_("I_UNDERSTAND_BUTTON"),
            data=InlineButtonsData.MESSAGE_TO_SUPPORT_CONFIRM_RULES), )

    @staticmethod
    def select_county(data_func=InlineButtonsData.select_language):

        items = [
            Button.inline(country, data=data_func(lang))
            for lang, country in SELECT_LANGUAGE.items() if lang in LANGUAGES
        ]

        buttons = [items[i:i + 2] for i in range(0, len(items), 2)]

        return buttons

    @staticmethod
    def get_media_caption(media_id: int):
        return (
            (
                Button.inline(text=_("GET_MEDIA_CAPTION_BUTTON"), data=InlineButtonsData.get_media_caption(media_id=media_id).encode()),
            ),
        )
