from typing import Optional, List
import yt_dlp
import tempfile
import os
import random
from pydantic import BaseModel, HttpUrl
from downloaders.base import BaseDownloaders, Media, Medias
from settings.config import MEDIAS_FOLDER
from settings.database import SessionLocal
from settings.logger import setup_logger
from models.youtube_cookie_model import YouTubeCookie

logger = setup_logger(__name__)


class YouTubeVideoFormat(BaseModel):
    quality: Optional[int]   #  240, 360, 720
    filesize: Optional[int]  # in bytes

class YouTubeVideoInfo(BaseModel):
    title: str
    description: Optional[str]
    upload_date: Optional[str]   # YYYYMMDD
    duration: Optional[int]      # seconds
    view_count: Optional[int]
    like_count: Optional[int]
    comment_count: Optional[int]
    channel_url: Optional[HttpUrl]
    thumbnail: Optional[HttpUrl]
    formats: List[YouTubeVideoFormat]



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
            logger.info(f"Temporary cookie file removed: {self.__tmp_cookie}")

    def __get_cookies(self) -> str | None:

        try:

            with SessionLocal() as session:

                cookie = session.query(YouTubeCookie).first()
                if not cookie or not cookie.youtube_cookie:
                    return None

                with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt") as tmp:
                    tmp.write(cookie.youtube_cookie)
                    self.__tmp_cookie = tmp.name
                    logger.info(f"Temporary cookie file created at: {self.__tmp_cookie}")

                return self.__tmp_cookie

        except Exception as e:
            logger.exception(e)
            return None

    async def get_media_qualitys(self) -> YouTubeVideoInfo | None:
        try:
            
            medias = await self.get_medias()
            if not medias or not medias.STATUS or not medias.MEDIAS or not medias.MEDIAS[0].info:
                return None
            
            info = medias.MEDIAS[0].info

            formats = info.get('formats', [])
            if not formats:
                return None
            
            video_formats = []
            duration = info.get('duration', None)

            for fmt in formats:
                if fmt.get("ext") == "mp4" and fmt.get("vcodec") != "none" and fmt.get("acodec") != "none":
                    tbr = fmt.get('tbr', None)
                    video_formats.append(
                        YouTubeVideoFormat(
                            quality=fmt.get('height', None),
                            filesize=int((tbr * 1000 / 8) * duration) if tbr and duration else None,
                        )
                    )

            return YouTubeVideoInfo(
                title=info.get('title', None),
                description=info.get('description', None),
                upload_date=info.get('upload_date', None),
                duration=duration,
                view_count=info.get('view_count', None),
                like_count=info.get('like_count', None),
                comment_count=info.get('comment_count', None),
                channel_url=info.get('channel_url', None),
                thumbnail=info.get('thumbnail', None),
                formats=video_formats
            )


        except Exception as e:
            logger.exception(e)
            self.medias.STATUS = False
            return self.medias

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
                    Media(
                        download_url=media_url,
                        media_type='mp4',
                        duration=info.get('duration', None),
                        width=info.get('width', None),
                        height=info.get('height', None),
                        info=info
                    )
                )
                self.medias.TITLE = info.get('title', None)
                self.medias.DESCRIPTION = info.get('description', None)
                self.medias.STATUS = True
                return self.medias

        except Exception as e:
            logger.exception(e)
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
