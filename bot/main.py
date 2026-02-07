import asyncio
from telethon.tl.functions.bots import SetBotCommandsRequest
from telethon.tl.types import BotCommandScopeDefault, BotCommand
from bot.buttons.commands import Commands
import logging
import os
from bot.settings.database import default_data
from bot.settings.config import MEDIAS_FOLDER, BOT_TOKEN
from bot.handlers import *

def main():
    
    default_data()

    if not os.path.exists(MEDIAS_FOLDER):
        os.mkdir(MEDIAS_FOLDER)

    logging.basicConfig(filename="log.log", filemode="a",format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
    logger = logging.getLogger(__name__)

    print("Bot Runned")
    client.start(bot_token=BOT_TOKEN)
    with open("/tmp/ready", "w") as f:
        f.write("ok")
    loop = asyncio.get_event_loop()

    loop.run_until_complete(client(SetBotCommandsRequest(
            scope=BotCommandScopeDefault(),
            lang_code='en',
            commands=[
                BotCommand(command=Commands.START.replace('/', ''), description='start'),
                BotCommand(command=Commands.CHANGE_COUNTRY_SETTING.replace('/', ''), description='change language'),
            ]
        )
    ))

    client.run_until_disconnected()


if __name__ == '__main__':

    try:
        main()
    except Exception as e:
        print("Error in run bot :", e)
