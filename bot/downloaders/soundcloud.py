import httpx
import tempfile
from sclib import SoundcloudAPI
from bot.downloaders.base import BaseDownloaders, Medias, Media
from bot.settings.config import MEDIAS_FOLDER


class SoundCloudDownloader(BaseDownloaders):

    def __init__(self, url):
        super().__init__(url)

        self.__soundcloud_client = SoundcloudAPI()

        
    async def __find_main_url(self, url: str) -> str | None:
        try:

            async with httpx.AsyncClient(verify=False, follow_redirects=True) as session:
                
                response = await session.head(url=url)

                if response.status_code != 200:
                    return None

                return str(response.url)
        
        except Exception as e:
            print('error in find', e)
            return None
    

    async def get_medias(self) -> Medias:

        try:

            if 'on.soundcloud.com' in self.url.lower():
                
                url = await self.__find_main_url(self.url)
                if not url:
                    self.medias.STATUS = False
                    return self.medias
                
                self.url = url
            
            media = self.__soundcloud_client.resolve(self.url)

            if not media:
                self.medias.STATUS = None
                return self.medias

            self.medias.MEDIAS.append(
                Media(
                    download_url=media.download_url,
                    media_type='mp3',
                )
            )

            self.medias.STATUS = True
            self.medias.TITLE = media.title
            self.medias.DESCRIPTION = media.description

            return self.medias

        except Exception as e:
            print('error in SoundCloudDownloader.get_medias: ', e)
            self.medias.STATUS = False
            return self.medias
        

    async def download_media(self, index: int) -> Media | None:
        
        try:

            media = self.__soundcloud_client.resolve(self.url)
            music = self.medias.MEDIAS[index]
            
            with tempfile.NamedTemporaryFile(
                        mode='wb+',
                        dir=MEDIAS_FOLDER,
                        prefix=media.title,
                        suffix=f'.mp3',
                        delete=False
                    ) as temp_file:
                        
                        media.write_mp3_to(temp_file)
                        temp_file.seek(0)
                        media_path = temp_file.name
            
            self.medias.MEDIAS[index].media_path = media_path
            return self.medias.MEDIAS[index]

        except Exception as e:
            print('error in SoundCloudDownloader.download_media :', e)
            return None
        