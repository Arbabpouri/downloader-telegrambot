from telethon import Button
from enum import IntEnum
from models import ChannelModel
from functions.translator import _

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
    INCREASE_USER_BALANCE = b"INCREASE_USER_BALANCE"
    REDUCE_USER_BALANCE = b"REDUCE_USER_BALANCE"
    CHANGE_BOT_INFO_SETTINGS = b"CHANGE_BOT_INFO_SETTINGS"
    CHANGE_TEXTS_SETTINGS = b"CHANGE_TEXTS_SETTINGS"
    CHANGE_RULES_TEXT = b"CHANGE_RULES_TEXT"
    CHANGE_HELP_TEXT = b"CHANGE_HELP_TEXT"
    CHANGE_SUPPORT_CHANNEL = b"CHANGE_SUPPORT_CHANNEL"
    CHANGE_START_MENU_TEXT = b"CHANGE_START_MENU_TEXT"
    CHANGE_MESSAGE_TO_SUPPORT_TEXT = b"CHANGE_MESSAGE_TO_SUPPORT_TEXT"
    JOINED_IN_CHANNEL = b"JOINED_IN_CHANNEL_"
    BACK_TO_ADMIN = b"BACK_TO_ADMIN"
    BACK_TO_ADMIN_SETTING = b"BACK_TO_ADMIN_SETTING"
    BACK_TO_CONFIGS_SETTING = b"BACK_TO_CONFIGS_SETTING"
    CANCEL_ADMIN = b"CANCEL_ADMIN"
    CANCEL_USER = b"CANCEL_USER"
    MESSAGE_TO_SUPPORT_CONFIRM_RULES = b"MESSAGE_TO_SUPPORT_CONFIRM_RULES"

    delete_channel = lambda channel_id: f"{InlineButtonsData.DELETE_CHANNEL.decode()}{channel_id}".encode()
    

class InlineButtonString:
    BOT_STATS_BUTTON = _("BOT_STATS_BUTTON")
    ADMIN_SETTING_PANEL_BUTTON = _("ADMIN_SETTING_PANEL_BUTTON")
    USER_SETTING_PANEL_BUTTON = _("USER_SETTING_PANEL_BUTTON")
    CHANNEL_PANEL_BUTTON = _("CHANNEL_PANEL_BUTTON")
    SEND_PANEL_BUTTON = _("SEND_PANEL_BUTTON")
    CHANGE_CONFIGS_BUTTON = _("CHANGE_CONFIGS_BUTTON")
    
    ADD_ADMIN_BUTTON = _("ADD_ADMIN_BUTTON")
    DELETE_ADMIN_BUTTON = _("DELETE_ADMIN_BUTTON")
    SHOW_ADMINS_BUTTON = _("SHOW_ADMINS_BUTTON")
    
    ADD_CHANNEL_BUTTON = _("ADD_CHANNEL_BUTTON")
    DELETE_CHANNEL_BUTTON = _("DELETE_CHANNEL_BUTTON")
    
    SEND_TO_USER_BUTTON = _("SEND_TO_USER_BUTTON")
    SEND_TO_USERS_BUTTON = _("SEND_TO_USERS_BUTTON")
    FORWARD_TO_USER_BUTTON = _("FORWARD_TO_USER_BUTTON")
    FORWARD_TO_USERS_BUTTON = _("FORWARD_TO_USERS_BUTTON")
    
    BAN_USER_BUTTON = _("BAN_USER_BUTTON")
    UNBAN_USER_BUTTON = _("UNBAN_USER_BUTTON")
    SHOW_USER_INFO_BUTTON = _("SHOW_USER_INFO_BUTTON")
    
    INCREASE_USER_BALANCE_BUTTON = _("INCREASE_USER_BALANCE_BUTTON")
    REDUCE_USER_BALANCE_BUTTON = _("REDUCE_USER_BALANCE_BUTTON")
    
    CHANGE_BOT_INFO_SETTINGS_BUTTON = _("CHANGE_BOT_INFO_SETTINGS_BUTTON")
    CHANGE_TEXTS_SETTINGS_BUTTON = _("CHANGE_TEXTS_SETTINGS_BUTTON")
    
    CHANGE_RULES_TEXT_BUTTON = _("CHANGE_RULES_TEXT_BUTTON")
    CHANGE_HELP_TEXT_BUTTON = _("CHANGE_HELP_TEXT_BUTTON")
    CHANGE_SUPPORT_CHANNEL_BUTTON = _("CHANGE_SUPPORT_CHANNEL_BUTTON")
    CHANGE_START_MENU_TEXT_BUTTON = _("CHANGE_START_MENU_TEXT_BUTTON")
    CHANGE_MESSAGE_TO_SUPPORT_TEXT_BUTTON = _("CHANGE_MESSAGE_TO_SUPPORT_TEXT_BUTTON")
    
    JOINED_IN_CHANNEL_BUTTON = _("JOINED_IN_CHANNEL_BUTTON")
    I_UNDERSTAND_BUTTON = _("I_UNDERSTAND_BUTTON")
    BACK_BUTTON = _("BACK_BUTTON")
    ACC_BUTTON = _("ACC_BUTTON")
    REJECT_BUTTON = _("REJECT_BUTTON")


# all backs enum, using for InlineButtons.back_to
class BackToEnum(IntEnum):
    ADMIN_PANEL = 0
    ADMIN_SETTING = 1
    BOT_SETTINGS_PANEL = 2
    

# All Inline Button
class InlineButtons:
    
    
    @staticmethod
    async def channels_panel(channels: list[ChannelModel], lang_func):
        
        buttons = []
        
        for channel in channels:
            buttons.append(
                (
                    Button.inline(text=lang_func("DELETE_CHANNEL_BUTTON"), data=InlineButtonsData.delete_channel(channel.channel_id)),
                    Button.url(text=channel.channel_name, url=channel.channel_url),
                )
            )

        buttons.append(
            (
                Button.inline(text=lang_func("ADD_CHANNEL_BUTTON"), data=InlineButtonsData.ADD_CHANNEL),
            )
        )
        
        buttons.append(
            (
                InlineButtons.back_to(BackToEnum.ADMIN_PANEL, lang_func),
            )
        )
        return buttons    
    
    @staticmethod
    def back_to(back_to: BackToEnum, lang_func):
        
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
                
        
        return Button.inline(text=lang_func(text), data=data)

    @staticmethod
    def check_joined_channel(lang_func):
        return (
            Button.inline(text=lang_func("JOINED_IN_CHANNEL_BUTTON"), data=InlineButtonsData.JOINED_IN_CHANNEL),
        )

    @staticmethod
    def admin_panel(lang_func):

        return (
            (
                Button.inline(text=lang_func("BOT_STATS_BUTTON"), data=InlineButtonsData.BOT_STATS),
            ),
            (
                Button.inline(text=lang_func("ADMIN_SETTING_PANEL_BUTTON"), data=InlineButtonsData.ADMIN_SETTING_PANEL),
                Button.inline(text=lang_func("USER_SETTING_PANEL_BUTTON"), data=InlineButtonsData.USER_SETTING_PANEL)
            ),
            (
                Button.inline(text=lang_func("SEND_PANEL_BUTTON"), data=InlineButtonsData.SEND_PANEL),
                Button.inline(text=lang_func("CHANNEL_PANEL_BUTTON"), data=InlineButtonsData.CHANNEL_PANEL)
            ),
            (
                Button.inline(text=lang_func("CHANGE_CONFIGS_BUTTON"), data=InlineButtonsData.CHANGE_CONFIGS),
            ),
        )

    @staticmethod
    def admin_setting(lang_func):

        return (
            (
                Button.inline(text=lang_func("ADD_ADMIN_BUTTON"), data=InlineButtonsData.ADD_ADMIN),
                Button.inline(text=lang_func("DELETE_ADMIN_BUTTON"), data=InlineButtonsData.DELETE_ADMIN)
            ),
            (
                Button.inline(text=lang_func("SHOW_ADMINS_BUTTON"), data=InlineButtonsData.SHOW_ADMINS),
            ),
            (
                InlineButtons.back_to(back_to=BackToEnum.ADMIN_PANEL, lang_func=lang_func),
            )
        )

    @staticmethod
    def user_setting(lang_func):

        return (
            (
                Button.inline(text=lang_func("BAN_USER_BUTTON"), data=InlineButtonsData.BAN_USER),
                Button.inline(text=lang_func("UNBAN_USER_BUTTON"), data=InlineButtonsData.UNBAN_USER),
            ),
            (
                Button.inline(text=lang_func("SHOW_USER_INFO_BUTTON"), data=InlineButtonsData.SHOW_USER_INFO),
            ),
            (
                Button.inline(text=lang_func("INCREASE_USER_BALANCE_BUTTON"), data=InlineButtonsData.INCREASE_USER_BALANCE),
                Button.inline(text=lang_func("REDUCE_USER_BALANCE_BUTTON"), data=InlineButtonsData.REDUCE_USER_BALANCE),
            ),
            (
                InlineButtons.back_to(back_to=BackToEnum.ADMIN_PANEL, lang_func=lang_func),
            )
        )

    @staticmethod
    def send_panel(lang_func):

        return (
            (
                Button.inline(text=lang_func("SEND_TO_USER_BUTTON"), data=InlineButtonsData.SEND_TO_USER),
                Button.inline(text=lang_func("SEND_TO_USERS_BUTTON"), data=InlineButtonsData.SEND_TO_USERS)
            ),
            (
                Button.inline(text=lang_func("FORWARD_TO_USER_BUTTON"), data=InlineButtonsData.FORWARD_TO_USER),
                Button.inline(text=lang_func("FORWARD_TO_USERS_BUTTON"), data=InlineButtonsData.FORWARD_TO_USERS)
            ),
            (
                InlineButtons.back_to(back_to=BackToEnum.ADMIN_PANEL, lang_func=lang_func),
            )
        )

    @staticmethod
    def configs_panel(lang_func):

        return (
            (
                Button.inline(text=lang_func("CHANGE_TEXTS_SETTINGS_BUTTON"), data=InlineButtonsData.CHANGE_TEXTS_SETTINGS),
            ),
            (
                Button.inline(text=lang_func("CHANGE_BOT_INFO_SETTINGS_BUTTON"), data=InlineButtonsData.CHANGE_BOT_INFO_SETTINGS),
            ),
            (
                InlineButtons.back_to(back_to=BackToEnum.ADMIN_PANEL, lang_func=lang_func),
            ),
        )

    @staticmethod
    def change_bot_info_settings(lang_func):

        return (
            (
                Button.inline(text=lang_func("CHANGE_SUPPORT_CHANNEL_BUTTON"), data=InlineButtonsData.CHANGE_SUPPORT_CHANNEL),
            ),
            (
                InlineButtons.back_to(back_to=BackToEnum.BOT_SETTINGS_PANEL, lang_func=lang_func),
            )
        )
    
    @staticmethod
    def change_texts_settings(lang_func):

        return (
            (
                Button.inline(text=lang_func("CHANGE_START_MENU_TEXT_BUTTON"), data=InlineButtonsData.CHANGE_START_MENU_TEXT),
            ),
            (
                Button.inline(text=lang_func("CHANGE_RULES_TEXT_BUTTON"), data=InlineButtonsData.CHANGE_RULES_TEXT),
            ),
            (
                Button.inline(text=lang_func("CHANGE_HELP_TEXT_BUTTON"), data=InlineButtonsData.CHANGE_HELP_TEXT),
            ),
            (
                Button.inline(text=lang_func("CHANGE_MESSAGE_TO_SUPPORT_TEXT_BUTTON"), data=InlineButtonsData.CHANGE_MESSAGE_TO_SUPPORT_TEXT),
            ),
            (
                InlineButtons.back_to(back_to=BackToEnum.BOT_SETTINGS_PANEL, lang_func=lang_func),
            ),
        )

    @staticmethod
    def cancel_admin(lang_func):

        return (
            Button.inline(text=lang_func("BACK_BUTTON"), data=InlineButtonsData.CANCEL_ADMIN),
        )

    @staticmethod
    def cancel_user(lang_func):

        return (
            Button.inline(text=lang_func("BACK_BUTTON"), data=InlineButtonsData.CANCEL_USER),
        )

    @staticmethod
    def message_to_support(lang_func):
        return (
            Button.inline(text=lang_func("I_UNDERSTAND_BUTTON"), data=InlineButtonsData.MESSAGE_TO_SUPPORT_CONFIRM_RULES),
        )
