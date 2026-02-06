import aiohttp
import tempfile
from bot.downloaders.base import BaseDownloaders, Media, Medias
from bot.settings.config import MEDIAS_FOLDER

class TwitterDownloader(BaseDownloaders):
    
    def __init__(self, url):
        super().__init__(url)
        
        self.__API_URL = f"https://twittermedia.b-cdn.net/media/?link={self.url}"
        self.__HEADERS = {
            "Accept": "*/*",
            "Accept-Encoding": "gzip, deflate, br, zstd",
            "Accept-Language": "en-US,en;q=0.9,fa;q=0.8",
            "Origin": "https://snaplytics.io",
            "Priority": "u=1, i",
            "Referer": "https://snaplytics.io/",
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36"
        }

        self.__DOWNLOAD_HEADERS = {
            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "accept-language": "en-US,en;q=0.9,fa;q=0.8",
            "cache-control": "max-age=0",
            "priority": "u=0, i",
            "sec-ch-ua": "\"Google Chrome\";v=\"143\", \"Chromium\";v=\"143\", \"Not A(Brand\";v=\"24\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Linux\"",
            "sec-fetch-dest": "document",
            "sec-fetch-mode": "navigate",
            "sec-fetch-site": "none",
            "sec-fetch-user": "?1",
            "upgrade-insecure-requests": "1",
            "user-agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36",
        }


    async def get_medias(self) -> Medias:
        
        try:

            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(30)) as session:

                async with session.get(self.__API_URL, headers=self.__HEADERS) as response:

                    if response.status != 200:
                        self.medias.STATUS = None
                        return self.medias
                    
                    response_data = await response.json()

                    if not response_data:
                        self.medias.STATUS = None
                        return self.medias

                    medias_geted = response_data.get('media', None)

                    if not medias_geted:
                        self.medias.STATUS = None
                        return self.medias
                    
                    for media in medias_geted:

                        media_type = media.get('type', None)
                        media_best_resolution = media.get('variants', None)

                        if media_best_resolution:
                            media_best_resolution = media_best_resolution[-1]
                            media_url = media_best_resolution.get('url', None)
                        else:
                            media_best_resolution = media.get('url', None)
                            media_url = media_best_resolution

                        if not media_type or not media_best_resolution or not media_url:
                            continue

                        self.medias.MEDIAS.append(
                            Media(
                                download_url=media_url,
                                media_type='jpg' if media_type == 'photo' else 'mp4'
                            )
                        )
                    
                    self.medias.TITLE = response_data.get('title', None)
                    self.medias.STATUS = True if self.medias.MEDIAS else None
                    return self.medias


        except Exception as e:
            print('error in TwitterDownloader.get_medias :', e)
            self.medias.STATUS = False
            return self.medias


    async def download_media(self, index: int) -> Media | None:
        

        try:

            media = self.medias.MEDIAS[index]

            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(50)) as session:

                async with session.get(media.download_url, headers=self.__DOWNLOAD_HEADERS) as response:

                    if response.status != 200:
                        return None
                    

                    with tempfile.NamedTemporaryFile(
                            mode='wb',
                            dir=MEDIAS_FOLDER,
                            suffix=f'.{media.media_type}',
                            delete=False
                        ) as temp_file:
                            
                            temp_file.write(await response.read())
                            temp_file.seek(0)
                            media_path = temp_file.name

                            self.medias.MEDIAS[index].media_path = media_path

                    self.medias.MEDIAS[index].media_path = media_path    
                    return  self.medias.MEDIAS[index]
                
        except Exception as e:
            print('error in TwitterDownloader.download_media :', e)
            return None
    