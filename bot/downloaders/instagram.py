import tempfile
import aiohttp
import re
import shortuuid
from bs4 import BeautifulSoup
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
                    
                    media_path = f"{MEDIAS_FOLDER}/{shortuuid.uuid()}.{mime_type}"
                    with open(media_path, "wb") as file:
                        file.write(await download_media.read())
                    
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
            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "accept-language": "en-US,en;q=0.9",
            "priority": "u=0, i",
            "sec-ch-ua": '"Not;A=Brand";v="99", "Google Chrome";v="139", "Chromium";v="139"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"Linux"',
            "sec-fetch-dest": "document",
            "sec-fetch-mode": "navigate",
            "sec-fetch-site": "none",
            "sec-fetch-user": "?1",
            "upgrade-insecure-requests": "1",
            "user-agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36"
        }

        # self.__COOKIES = {
        #     "_ym_uid": "1763820516125791956",
        #     "_ym_d": "1763820516",
        #     "_ym_isad": "2",
        #     "XSRF-TOKEN": "eyJpdiI6IkFVQWx5bndFeER5T2RhUGVFQUUyZnc9PSIsInZhbHVlIjoiY1lkdzllOHlJN3JZY0Ztamp5L1RNK0tVbVZRV0Q4TVBudlhkSTFGbGdXMVg5VmNMeEduWUk5dFU3SjlRc3VvNjNtRVZ3TXlSdEpNMmV3WnMxejVaZ1lVKytOYk8wMWttSUhmbzVZMWR3YUVZZlFSZU93Yi80L2hsd2JvZXhWL0QiLCJtYWMiOiI0MTM0OWIxZGVhMGI2YmNmNjgxZDMxNmEwMzA1MjFmNDgzYWZiMTYxZmVjZTA0YzVjZGQ5YWQ2MmZkY2FhNzBlIn0=",
        #     "vidclear_session": "eyJpdiI6ImdqRXVsVzdMSGxEaGF0UFZBOHNVQkE9PSIsInZhbHVlIjoibzVpTVFGWkQzRjdTaHBmY3k1UU44MGc4VVM4VTBrRjlNWXQ2aXd2ZGlKTWhrc00zWmhyOTZmN3dnZzFONU1pSU5uRWVzdFFjUCsvMzhvTHd6RHhEY3VUdEJuRVlIZUE4bWJSQ3N6M083N0xKdzFHMm81Tjd0KzN0amxsZEI4NFciLCJtYWMiOiIxNGVhNGZkMmNmMzYyOWM3OWI0Y2I5NTk3YmZlZWVhNmM2MjliZGIyZmUzMzFhMjlmMmFkN2E3YTEyNGVjYWIyIn0="
        # }
        
        self.__DOWNLOAD_HEADERS = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36",
            "Accept": "*/*",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
        }


    async def get_medias(self) -> Medias:
        
        try:

            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(120)) as session:
                
                async with session.post(url=self.__API_URL, headers=self.__HEADERS, timeout=120) as get_medias:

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
                    soup = BeautifulSoup(html_content, 'html.parser')

                    if links:
                        links = list(set(links))
                        
                        p = soup.find('p', attrs={'class': 'text-sm', 'style': 'word-break: break-word; max-width: 100%;'})

                        if p:
                            text = p.get_text(separator="\n").strip()
                            self.medias.DESCRIPTION = text

                        self.medias.STATUS = True

                        for link in links:
                            link = unquote(link)
                            match = re.search(r"media=(https://scontent.+?)&name=", link)
                            if match:
                                real_url = match.group(1)
                                self.medias.MEDIAS.append(
                                    Media(
                                        download_url=real_url,
                                    )
                                )
                        return self.medias

                    # account_profile = soup.find(
                    #     'img', 
                    #     attrs={
                    #         'alt': 'Instagram Logo', 
                    #         'class': 'rounded-circle', 
                    #         'style': 'width: 100px; height: 100px;',
                    #     }
                    # )
                    
                    # if account_profile and account_profile.get('src', None):
                    #     self.medias.STATUS = True
                    #     self.medias.MEDIAS.append(
                    #         Media(
                    #             download_url=account_profile.get('src', None)
                    #         )
                    #     )
                    #     return self.medias
                    
                    self.medias.STATUS = None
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

            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(120)) as session:
                async with session.get(url=media.download_url, headers=self.__HEADERS, timeout=120) as download_media:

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
                    
                    self.medias.MEDIAS[index].media_path = media_path
                    return self.medias.MEDIAS[index]

        except Exception as e:
            print('error in InstagramDownloader.download_media :', e)
            return None
