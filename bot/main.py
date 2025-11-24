import logging
import os
from settings.database import default_data
from settings.config import MEDIAS_FOLDER, BOT_TOKEN
from handlers import *

def main():

    if not os.path.exists(MEDIAS_FOLDER):
        os.mkdir(MEDIAS_FOLDER)
    
    if not os.path.exists("downloads_sessions"):
        os.mkdir("downloads_sessions")

    logging.basicConfig(filename="log.log", filemode="a",format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
    logger = logging.getLogger(__name__)

    print("Bot Runned")
    client.start(bot_token=BOT_TOKEN)
    client.run_until_disconnected()


if __name__ == '__main__':

    try:
        default_data()
        main()
    except Exception as e:
        print("Error in run bot :", e)
