import yt_dlp
import tempfile
import os
import random
from downloaders.base import BaseDownloaders, Media, Medias
from settings.config import MEDIAS_FOLDER
from settings.database import SessionLocal
from models.youtube_cookie_model import YouTubeCookie


class YouTubeDownloader(BaseDownloaders):

    def __init__(self, url):
        super().__init__(url)

        self.__tmp_cookie = None

        self.__ydl_opts = {
            'outtmpl': f'{MEDIAS_FOLDER}/%(id)s.%(ext)s',
            'format':
            'bestvideo[ext=mp4][vcodec^=avc1][height<=720]+bestaudio[acodec^=mp4a]/best[ext=mp4][vcodec^=avc1][height<=720]/best[ext=mp4][height<=720]',
            'merge_output_format': 'mp4',
            'concurrent_fragment_downloads': 2,
            'fragment_retries': 5,
            'retries': 5,
            'continuedl': True,
            'no_write_pages': True,
            'quiet': True,
            'no_warnings': True,
            'ignoreerrors': True,
            'nocheckcertificate': True,
            'http_headers': {
                "User-Agent":
                random.choice([
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
                    "Mozilla/5.0 (X11; Linux x86_64)",
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_4)"
                ]),
                'Referer':
                'https://www.youtube.com/',
                'Origin':
                'https://www.youtube.com',
                'Accept-Language':
                'en-US,en;q=0.9',
                'Sec-Fetch-Mode':
                'navigate',
            },
            'noplaylist': True,
            'force_overwrites': True,
            'sleep_interval_requests': 0.4,
            'max_sleep_interval_requests': 1.2,
            'throttled_rate': 1024 * 1024,
            'socket_timeout': 30,
            'skip_unavailable_fragments': True,
        }

    def remove_cookie(self):

        try:

            if not (self.__tmp_cookie and os.path.exists(self.__tmp_cookie)):
                return

            with open(self.__tmp_cookie, "r") as cookie_file:

                with SessionLocal() as  session:
                    cookie = session.query(YouTubeCookie).first()
                    
                    if not cookie:
                        cookie = YouTubeCookie()
                        session.add(cookie)
                    
                    cookie.youtube_cookie = cookie_file.read()
                    session.commit()

        finally:

            if not (self.__tmp_cookie and os.path.exists(self.__tmp_cookie)):
                return

            os.remove(self.__tmp_cookie)

    def __get_cookies(self) -> str | None:

        try:

            with SessionLocal() as session:

                cookie = session.query(YouTubeCookie).first()
                if not cookie or not cookie.youtube_cookie:
                    return None

                with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt") as tmp:
                    tmp.write(cookie.youtube_cookie)
                    self.__tmp_cookie = tmp.name

                return self.__tmp_cookie

        except Exception as e:
            print(f"error in YouTubeDownloader.__get_cookies :", e.__repr__())
            return None

    async def get_medias(self) -> Medias:

        try:

            cookie_path = self.__get_cookies()
            if not cookie_path:
                self.medias.STATUS = None
                return self.medias

            self.__ydl_opts['cookiefile'] = cookie_path

            with yt_dlp.YoutubeDL(self.__ydl_opts) as ydl:
                info = ydl.extract_info(self.url, download=False)

                if not info:
                    self.medias.STATUS = None
                    return self.medias

                media_url = info.get('url', None)

                if not media_url:
                    self.medias.STATUS = 401
                    return self.medias

                self.medias.MEDIAS.append(
                    Media(download_url=media_url,
                          media_type='mp4',
                          duration=info.get('duration', None),
                          width=info.get('width', None),
                          height=info.get('height', None),
                          info=info))
                self.medias.TITLE = info.get('title', None)
                self.medias.DESCRIPTION = info.get('description', None)
                self.medias.STATUS = True
                return self.medias

        except Exception as e:
            print(f"error in YouTubeDownloader.get_medias :", e)
            self.medias.STATUS = False
            return self.medias

    async def download_media(self, index: int) -> Media | None:

        try:

            media = self.medias.MEDIAS[index]

            filesize = media.info.get('filesize', None)

            if filesize and filesize > 1 * 1024 * 1024 * 1024:
                return None

            with yt_dlp.YoutubeDL(self.__ydl_opts) as ydl:

                ydl.download([self.url])

                name = media.info.get('id', None)
                ext = media.info.get('ext', None)

                if not name or not ext:
                    self.medias.STATUS = None
                    return self.medias

                media_path = ydl.prepare_filename(media.info)

                if not os.path.exists(media_path):
                    return None

                self.medias.MEDIAS[index].media_path = media_path
                return self.medias.MEDIAS[index]

        except Exception as e:
            print(f"error in YouTubeDownloader.download_media :", e)
            return None
