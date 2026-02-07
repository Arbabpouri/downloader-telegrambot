import os
import httpx
import tempfile
import yt_dlp
from bot.downloaders.base import BaseDownloaders, Medias, Media
from bot.settings.config import MEDIAS_FOLDER


class SoundCloudDownloader(BaseDownloaders):

    def __init__(self, url):
        super().__init__(url)

        self.__ytdlp_opts = {
            "format": 'ba[ext=mp3]',
            "quiet": True,
            "no_warnings": True,
            "outtmpl": f"{MEDIAS_FOLDER}/%(title)s.%(ext)s",

            'postprocessors': [
                {
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                },
                {
                "key": "EmbedThumbnail",
                },
            ],
        }
  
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
            
            with yt_dlp.YoutubeDL(self.__ytdlp_opts) as ydl:
                
                info = ydl.extract_info(self.url, download=False)
                if not info:
                    return self.medias
                
                formats = info.get('formats', [])
                if not formats:
                    return self.medias

                for format in formats:
                    if format.get('acodec') == 'mp3' and format.get('ext') == 'mp3':
                        self.__ytdlp_opts['format'] = format.get('format_id')
                        download_url = format.get('url')
                        break
                else:
                    download_url = info.get('url')
                
                self.medias.MEDIAS.append(
                    Media(
                        download_url=download_url,
                        duration=int(info.get('duration', 0)),
                        info=info,
                        media_type='mp3',
                        thumbnail=info.get('thumbnail'),
                    )
                )
                self.medias.TITLE = info.get('title')
                self.medias.DESCRIPTION = info.get('description')
                self.medias.STATUS = True
                return self.medias

        except Exception as e:
            print('error in SoundCloudDownloader.get_medias: ', e)
            self.medias.STATUS = False
            return self.medias
        
    async def download_media(self, index: int) -> Media | None:
        
        try:

            music = self.medias.MEDIAS[index]
            
            with yt_dlp.YoutubeDL(self.__ytdlp_opts) as ydl:
                info = ydl.extract_info(self.url, download=True)
                if not info:
                    return None
                
                media_path = ydl.prepare_filename(info)
                self.medias.MEDIAS[index].media_path = media_path
                return self.medias.MEDIAS[index]

            return None

        except Exception as e:
            print('error in SoundCloudDownloader.download_media :', e)
            return None
