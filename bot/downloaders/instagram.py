import tempfile
import aiohttp
import re
from bs4 import BeautifulSoup
from urllib.parse import urlparse, unquote
from bot.downloaders.base import BaseDownloaders, Media, Medias
from bot.settings.config import MEDIAS_FOLDER


def extract_story_username(url: str):

    patterns = [
        r"instagram\.com/stories/([^/]+)/",
        r"instagram\.com/s/([^/?]+)",
        # r"instagram\.com/reel/([^/?]+)",
        r"instagram\.com/([^/?]+)/story",
    ]

    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)

    return None


class InstagramDownloader(BaseDownloaders):
    
    def __init__(self, url):
        super().__init__(url)
    
    
    async def get_medias(self):
        pass
    
    
    async def download_media(self, index):
        pass
    
    