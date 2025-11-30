from telethon import Button
from functions.translator import _

class TextButtons:

    START_MENU = (
        (
            Button.text(_("ADD_BOT_TO_GROUP"), resize=True, single_use=True),
        ),
        (
            Button.text(_("CHANGE_COUNTRY_SETTING"), resize=True, single_use=True),
        )
    )
