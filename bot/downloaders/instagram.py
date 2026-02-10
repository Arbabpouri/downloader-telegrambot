import re
import aiohttp
import re
from anyio import NamedTemporaryFile
from urllib.parse import urlparse, unquote
from bot.downloaders.base import BaseDownloaders, Media, Medias
from bot.settings.config import MEDIAS_FOLDER
from bot.settings.logger import setup_logger

logger = setup_logger(__name__)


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
        
        self._api_url = "https://api.fast-creat.ir/instagram"
        self._params = {
            "apikey": "2056493966:RywVZnCq0l2dAXs@Api_ManagerRoBot",
            "type": "post2",
            "url": self.url
        }
        self._headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        }
        
        self._extract_w_h_regex = r"(\d+)x(\d+)p\s+(\d+)"
    
    async def get_medias(self) -> Medias:
        try:
            
            async with aiohttp.ClientSession() as session:
                
                async with session.get(self._api_url, params=self._params) as response:
                    
                    if response.status != 200:
                        return self.medias
                                        
                    data = await response.json(encoding='utf-8')
                    if data.get('status', None) != 'successfully':
                        return self.medias
                    
                    data = data.get('result', {})
                    if not (data and data.get('ok', None)):
                        return self.medias
                    
                    files = data.get('files', [])
                    if not files:
                        return self.medias
                                        
                    for file in files:
                        width = height = _ = None
                        quality = file.get('quality', None)
                        ext = file.get('ext', None)
                        if not (ext and str(ext).lower() in ("mp4", "jpg", "png")):
                            continue
                        if quality:
                            match = re.match(self._extract_w_h_regex, quality)
                            if match:
                                width, height, _ = map(int, match.groups())
                        self.medias.MEDIAS.append(
                            Media(
                                download_url=file.get('url', None),
                                media_type=ext,
                                width=width,
                                height=height,
                            )
                        )

                    self.medias.DESCRIPTION = data.get("title", None)
                    self.medias.STATUS = True
                    return self.medias
        
        except Exception as e:
            logger.error("instagram error", exc_info=e)
            self.medias.STATUS = False
            return self.medias
    
    async def download_media(self, index) -> Media | None:
        
        try:
            
            media = self.medias.MEDIAS[index]
            
            if not media.download_url:
                return None
            
            async with aiohttp.ClientSession() as session:
                async with session.get(media.download_url, headers=self._headers) as response:
                    
                    if response.status != 200:
                        return None

                    async with NamedTemporaryFile('wb', dir=MEDIAS_FOLDER, delete=False) as f:
                        await f.write(await response.read())
                        media.media_path = f.name
                        self.medias.MEDIAS[index] = media
                        return media
            
            return None
        
        except Exception as e:
            logger.error("error in instagram", exc_info=e)
            return None    
