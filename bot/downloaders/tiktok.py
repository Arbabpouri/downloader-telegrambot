import aiohttp
import tempfile
from bs4 import BeautifulSoup
from bot.downloaders.base import BaseDownloaders, Media, Medias
from bot.settings.config import MEDIAS_FOLDER


class TikTokDownloader(BaseDownloaders):

    def __init__(self, url):
        super().__init__(url)

        self.__api_url = "https://ssstik.io/abc?url=dl"
        self.__a_class_download_url = "pure-button pure-button-primary is-center u-bl dl-button download_link without_watermark vignette_active notranslate"
        self.__p_class_caption = "maintext"
        self.__header_tiktokcdn = {
            "User-Agent":
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Accept": "*/*",
            "Accept-Language": "en-US,en;q=0.9",
            "Connection": "keep-alive",
        }
        self.__header_ssstik = {
            'User-Agent':
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/87.0.4280.88 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9',
        }

        self.__download_post_data = {
            "id": self.url,
            "locale": "en",
            "tt": "MnZQcWQ2",
        }

    async def get_medias(self) -> Medias:
        try:
            async with aiohttp.ClientSession(
                    timeout=aiohttp.ClientTimeout(120)) as session:

                async with session.post(self.__api_url,
                                        headers=self.__header_ssstik,
                                        data=self.__download_post_data,
                                        timeout=120) as response:

                    if response.status != 200:
                        self.medias.STATUS = None
                        return self.medias

                    soup = BeautifulSoup(await response.text(), "html.parser")

                    download_url = soup.find(
                        "a", attrs={"class": self.__a_class_download_url})

                    if not download_url:

                        self.medias.STATUS = None
                        return self.medias

                    title_tag = soup.find("h2")
                    caption_tag = soup.find(
                        "p", attrs={"class": self.__p_class_caption})
                    title = title_tag.get_text(
                        strip=True) if title_tag else None
                    caption = caption_tag.get_text(
                        strip=True) if caption_tag else None

                    self.medias.MEDIAS.append(
                        Media(download_url=download_url.get('href'),
                              media_type='mp4'))

                    self.medias.TITLE = title
                    self.medias.DESCRIPTION = caption
                    self.medias.STATUS = True

                    return self.medias

        except Exception as e:
            print(f"error in TikTokDownloader.get_medias :", e)
            self.medias.STATUS = False
            return self.medias

    async def download_media(self, index: int) -> Media | None:

        try:

            media = self.medias.MEDIAS[index]

            async with aiohttp.ClientSession(
                    timeout=aiohttp.ClientTimeout(120)) as session:

                async with session.get(media.download_url,
                                       headers=self.__header_tiktokcdn,
                                       timeout=120) as response:

                    if response.status == 200:

                        content_type = response.headers.get(
                            "Content-Type", "").lower()
                        if ";" in content_type:
                            content_type = content_type.split(";",
                                                              1)[0].strip()

                        if content_type.startswith("video/"):
                            mime_type = "mp4"
                        elif content_type.startswith("image/"):
                            mime_type = "jpg"
                        else:
                            mime_type = "mp4"

                        with tempfile.NamedTemporaryFile(
                                mode='wb',
                                dir=MEDIAS_FOLDER,
                                suffix=f'.{mime_type}',
                                delete=False) as temp_file:

                            temp_file.write(await response.read())
                            temp_file.seek(0)
                            media_path = temp_file.name

                            self.medias.MEDIAS[index].media_path = media_path
                            self.medias.MEDIAS[index].media_type = mime_type

                        return self.medias.MEDIAS[index]

                    else:

                        return None

        except Exception as e:
            print(f"error in TikTokDownloader.download_media :", e)
            return None
