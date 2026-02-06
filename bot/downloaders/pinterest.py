import aiohttp
import tempfile
import json
from bs4 import BeautifulSoup
from bot.downloaders.base import BaseDownloaders, Media, Medias
from bot.settings.config import MEDIAS_FOLDER


class PinterestDownloader(BaseDownloaders):

    def __init__(self, url):
        super().__init__(url)
    
    async def get_medias(self) -> Medias:

        try:
            media = None
            async with aiohttp.ClientSession() as session:
                async with session.get(self.url) as response:

                    if response.status != 200:
                        self.medias.STATUS = None
                        return self.medias
                    
                    soup = BeautifulSoup(await response.text(), 'html.parser')

                    video_tag = soup.find("script", {"data-test-id": "video-snippet"})

                    if video_tag and video_tag.string:

                        try:
                            data = json.loads(video_tag.string)
                            if "contentUrl" in data:
                                
                                media = data["contentUrl"]
                                media_type = "mp4"
                                caption = data.get("name") or data.get("description")
                        
                        except Exception as e:
                            print("Error parsing video JSON data:", e)

                        
                    if not media:
                        image_tag = soup.find("img", {"elementtiming": "closeupImage"})
                        if image_tag and image_tag.get("src"):
                            media = image_tag["src"]
                            media_type = "jpg"
                            caption = image_tag.get("alt") or soup.select_one("title").text
                    
                    if not caption:
                        caption = "no caption"
                    
                    if media:

                        self.medias.STATUS = True
                        self.medias.TITLE = soup.select_one('title').text
                        self.medias.DESCRIPTION = caption
                        self.medias.MEDIAS.append(Media(download_url=media, media_type=media_type))
                        return self.medias
                    
                    else:            
                        self.medias.STATUS = None
                        return self.medias
                    
        except Exception as e:
            print(f"Error fetching medias from {self.url}: {e}")
            self.medias.STATUS = None
            return self.medias
            

    async def download_media(self, index: int) -> Media | None:
        

        try:

            media = self.medias.MEDIAS[index]

            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(30)) as session:

                async with session.get(media.download_url) as response:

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
                    return self.medias.MEDIAS[index]

        except Exception as e:
            print(f"error in PinterestDownloader.download_media :", e)
            return None
