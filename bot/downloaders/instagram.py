import tempfile
import aiohttp
from urllib.parse import urlparse
from downloaders.base import BaseDownloaders, Media, Medias
from settings.config import MEDIAS_FOLDER


tempfile.tempdir = MEDIAS_FOLDER

class InstagramDownloader(BaseDownloaders):

    def __init__(self, url):

        super().__init__(url)

        self.__API_URL = f"https://vdser.vercel.app/api/insta?link={self.url}"
        self.__HEADERS = {
            "Host": "vdser.vercel.app",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36",
            "Accept": "*/*",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Content-Type": "application/x-www-form-urlencoded",
            "Origin": 'https://socialdownload.vercel.app',
            "Refer": "https://socialdownload.vercel.app/"
        }
        
        self.__DOWNLOAD_HEADERS = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36",
            "Accept": "*/*",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
        }

    async def get_medias(self) -> Medias:
        
        try:

            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(20)) as session:
                
                async with session.get(url=self.__API_URL, headers=self.__HEADERS) as get_medias:
                    
                    if get_medias.status != 200:
                        self.medias.STATUS = None
                        return self.medias
                    
                    results = await get_medias.json()
                                        
                    medias = results.get('data', None)
                    
                    if not medias:
                        self.medias.STATUS = None
                        return self.medias
                            
                for media in medias:
                    
                    media_url = media.get('url', None)
                    media_type = media.get("type", None)
                       
                    self.medias.MEDIAS.append(
                        Media(
                            download_url=media_url,
                            media_type=media_type
                        )
                    )
                
                self.medias.STATUS = True
                    
                return self.medias

        except Exception as e:
            print('error in InstagramDownloader.get_medias :', e.__repr__())
            self.medias.STATUS = False
            return self.medias

    async def download_media(self, index: int) -> Media | None:
        try:

            media = self.medias.MEDIAS[index]

            if not media.download_url:
                return None

            parsed = urlparse(media.download_url)

            if not parsed.netloc:
                return None
            
            host = parsed.netloc
            self.__DOWNLOAD_HEADERS["Host"] = host

            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(30)) as session:
                async with session.get(url=media.download_url, headers=self.__DOWNLOAD_HEADERS) as download_media:

                    if download_media.status != 200:
                        return None
                    
                    filename = download_media.headers.get("Content-Disposition", "").lower()
                    mime_type = filename.split('.')[-1]

                    with tempfile.NamedTemporaryFile(
                        mode='wb',
                        dir=MEDIAS_FOLDER,
                        suffix=f'.{mime_type}',
                        delete=False
                    ) as temp_file:
                        
                        temp_file.write(await download_media.read())
                        temp_file.seek(0)
                        media_path = temp_file.name
                    
                    self.medias.MEDIAS[index].media_path = media_path
                    return self.medias.MEDIAS[index]

        except Exception as e:
            print('error in InstagramDownloader.download_media :', e)
            return None
