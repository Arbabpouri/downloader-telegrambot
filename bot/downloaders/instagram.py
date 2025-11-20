import aiohttp
import tempfile
import re
import shortuuid
from urllib.parse import urlparse, unquote
from downloaders.base import BaseDownloaders, Media, Medias
from settings.config import MEDIAS_FOLDER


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


class InstagramDownloaderV2(BaseDownloaders):

    def __init__(self, url):

        super().__init__(url)

        self.__API_URL = f"https://insta-save.net/content.php?url={self.url}"
        self.__HEADERS = {
            "accept": "*/*",
            "accept-language": "en-US,en;q=0.9,fa;q=0.8",
            "content-type": "application/x-www-form-urlencoded",
            "priority": "u=1, i",
            "referer": "https://insta-save.net/",
            "sec-ch-ua": '"Not;A=Brand";v="99", "Google Chrome";v="139", "Chromium";v="139"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Linux\"",
            "sec-fetch-dest": "empty",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "same-origin",
            "user-agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36"
        }

        # self.__COOKIES = {
        #     "XSRF-TOKEN": "eyJpdiI6IkQ5cWd2Y1Ewd3B5bkZKRGtGSnBQMlE9PSIsInZhbHVlIjoiT0hmYkxrWW1aZUJiRkRmaDdUSUc4UWkvU1NjZTVoWUZ2VTIvNk1LODcyQUhKbjBGYjEvZGIzTE9Hemw2YjEyNm1RbVdCbnZhRlJ4SzIzWnY4UjNhU3VwckVzTnpjcHJBK2pNeDVzM0VnazJqQ3Q5RStVb0t0dm9xNmJPZno2MHkiLCJtYWMiOiJjNjlkMGRhY2ZmY2VmOWU5ZTcwM2NlMDY0ZDhlYTQ3NjZmNjJlNGQyNjM3OGY4MzMzZDdhNGY2ZDJiMzI0NTJkIn0=",
        #     "vidclear_session": "eyJpdiI6ImpFSmNnQWFkQWlXc2xLTHpsTHVpaEE9PSIsInZhbHVlIjoiM0hNaEFEWDA0bUpjNGlNVkdSWHd0WHV4VG0yMnB1ZS9yM0lzNFZnNlptNGd4TGg5bjVHc3JCek8xQWx4WGdsbmRwYlo1L2N1M1JtcDY1N2VBYWhJTE90Zk9ESkV0RzNEdkRid0Q2a1h6eGlHUjJ3STBRZjRpc1BkSVk4aUFOUEwiLCJtYWMiOiJlYzllMzY4YmRmYjE0OGJmOWMxMWU5ZTkzOWUyNjY2NzQzZWMzZWZjZDk3OWE5OTcwZDkwYmYyNjM1M2FhOTQzIn0="
        # }
        
        self.__DOWNLOAD_HEADERS = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36",
            "Accept": "*/*",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
        }


    async def get_medias(self) -> Medias:
        
        try:

            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(20)) as session:
                
                async with session.post(url=self.__API_URL, headers=self.__HEADERS) as get_medias:
                    
                    if get_medias.status != 200:
                        self.medias.STATUS = None
                        return self.medias
                    
                    result = await get_medias.json()
                    status = result.get('status', None)
                    
                    if not result or not status or status != 'ok':
                        self.medias.STATUS = None
                        return self.medias
                    
                    html_content = result.get('html', None)
                    if not html_content:
                        self.medias.STATUS = None
                        return self.medias
                    
                    pattern = r'<a[^>]+href="([^"]*media\.php\?media[^"]+)"[^>]*>(?:.|\n)*?(?:Download|Download HD)(?:.|\n)*?<\/a>'

                    links = re.findall(pattern, html_content, flags=re.IGNORECASE)
                    links = list(set(links))

                    if not links:
                        self.medias.STATUS = None
                        return self.medias

                    self.medias.STATUS = True
                    self.medias.MEDIAS = [Media(download_url=unquote(link.replace('https://insta-save.net/media.php?media=', ''))) for link in links]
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
                    
                    filename = download_media.headers.get("Content-Type", "").lower()
                    mime_type = 'mp4' if filename == 'video/mp4' else 'jpg'
                    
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
