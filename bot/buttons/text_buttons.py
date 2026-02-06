from telethon import Button
from bot.functions.translator import _

class TextButtons:

    @staticmethod
    def START_MENU():
        return (
            (
                Button.text(_("ADD_BOT_TO_GROUP"), resize=True, single_use=True),
            ),
            (
                Button.text(_("CHANGE_COUNTRY_SETTING"), resize=True, single_use=True),
            )
        )
