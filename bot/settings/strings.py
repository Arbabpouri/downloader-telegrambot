from functions.translator import _

<<<<<<< HEAD
# region functions

# def bot_stats(users: int, channels: int, users_today: int, users_7day: int, users_30day: int, downloads_today: int) -> str:
#     return _(
#         "BOT_STATS"
#     )

# def show_admins(admins) -> str:
#     return _(
#         "SHOW_ADMINS"
#     )

# def message_sended(success_num: int) -> str:
#     return _(
#         "MESSAGE_SENDED"
#     )

# def channel_deleted(channel) -> str:
#     return _(
#         "CHANNEL_DELETED"
#     )

# def user_info(user) -> str:
#     return _(
#         "USER_INFO"
#     )

# def increase_user_balance(value: float | int) -> str:
#     return _(
#         "INCREASE_USER_BALANCE"
#     )

# def reduce_user_balance(value: float | int) -> str:
#     return _(
#         "REDUCE_USER_BALANCE"
#     )

# def media_downloaded(title: Optional[str] = None, description: Optional[str] = None) -> str:
#     return _(
#         "MEDIA_DOWNLOADED"
#     )

# endregion

=======
>>>>>>> 047c3f7 (fix import)
# region variable

BOT_STATS = _("BOT_STATS")
SHOW_ADMINS = _("SHOW_ADMINS")
MESSAGE_SENDED = _("MESSAGE_SENDED")
CHANNEL_DELETED = _("CHANNEL_DELETED")
USER_INFO = _("USER_INFO")
MEDIA_DOWNLOADED = _("MEDIA_DOWNLOADED")
ADMIN_PANEL = _("ADMIN_PANEL")
CONTACT_US = _("CONTACT_US")
SELECT = _("SELECT")
BACKED = _("BACKED")
NEW_UPDATE = _("NEW_UPDATE")
DELETED = _("DELETED")
CANCELED = _("CANCELED")
ADDED = _("ADDED")
NO_YOU = _("NO_YOU")
IS_CREATOR = _("IS_CREATOR")
USER_EXIST = _("USER_EXIST")
USER_NOT_EXIST = _("USER_NOT_EXIST")
ENTER_USER_ID = _("ENTER_USER_ID")
ENTER_TEXT = _("ENTER_TEXT")
ENTER_VALUE = _("ENTER_VALUE")
ADD_CHANNEL = _("ADD_CHANNEL")
ENTER_URL = _("ENTER_URL")
PLEASE_START_BOT = _("PLEASE_START_BOT")
ENTER_NUMBER = _("ENTER_NUMBER")
BOT_NOT_ADMIN = _("BOT_NOT_ADMIN")
ERROR = _("ERROR")
UPDATED = _("UPDATED")
TEXT_IS_LONG = _("TEXT_IS_LONG")
ENTER_MESSAGE = _("ENTER_MESSAGE")
SENDING = _("SENDING")
CHANNEL_ALREADY_EXIST = _("CHANNEL_ALREADY_EXIST")
JOIN_TO_CHANNELS = _("JOIN_TO_CHANNELS")
NOT_SEND = _("NOT_SEND")
SEND_AMOUNT = _("SEND_AMOUNT")
SENDED = _("SENDED")
MEDIA_NOT_FOUND = _("MEDIA_NOT_FOUND")
UPLOADING = _("UPLOADING")
PLEASE_WAIT = _("PLEASE_WAIT")
DELETE_MEDIA_WARN = _("DELETE_MEDIA_WARN")
START_MENU = _("START_MENU")
RULES = _("RULES")
HELP = _("HELP")
MESSAGE_TO_SUPPORT_TEXT = _("MESSAGE_TO_SUPPORT_TEXT")

# endregion

# region variable for change


class StringsVariableChangable:
    START_MENU = "<b>سلام، فقط کافیه لینک چیزی که میخوای دانلود کنی رو کپی کنی و اینجا بفرستی ❤️</b>"
    RULES = "متن پیش فرض قوانین"
    HELP = "متن پیش فرض راهنما"
    MESSAGE_TO_SUPPORT_TEXT = "متن پیشفرض توجیح کاربر برای پیام به پشتیبانی"


# endregion
