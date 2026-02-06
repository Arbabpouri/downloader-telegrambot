from bot.downloaders.instagram import InstagramDownloader
from bot.downloaders.soundcloud import SoundCloudDownloader
from bot.downloaders.tiktok import TikTokDownloader
from bot.downloaders.youtube import YouTubeDownloader
from bot.downloaders.pinterest import PinterestDownloader
from bot.downloaders.twitter import TwitterDownloader
import re
import logging

logger = logging.getLogger(__name__)

def get_downloader(url) -> (
    InstagramDownloader | 
    SoundCloudDownloader | 
    TikTokDownloader | 
    YouTubeDownloader | 
    PinterestDownloader | 
    None
):

    try:
        downloader = None

        if re.match(r"(http(s)?:\/\/)?(www\.)?(instagram\.com\/.+)", url):
            downloader = InstagramDownloader(url)
            logger.info("Instagram downloader selected")

        elif re.match(r"https?://(?:www\.)?(?:m\.|on\.)?soundcloud\.com/[^\s]+", url):
            downloader = SoundCloudDownloader(url)
            logger.info("SoundCloud downloader selected")

        elif re.match(r"(http(s)?:\/\/)?(www\.)?(vm\.|vt\.)?tiktok\.com\/.*", url):
            downloader = TikTokDownloader(url)
            logger.info("TikTok downloader selected")

        elif re.match(r"((http(s)?:\/\/))?(www\.)?(?:[\w-]+\.)*(?:pinterest\.[a-z.]+\/pin\/[\w\-\/]+|pinterest\.[a-z.]+\/[\w.-]+\/[\w.-]+|pinterest\.[a-z.]+\/[\w.-]+|pin\.it\/[\w]+)", url):
            downloader = PinterestDownloader(url)
            logger.info("Pinterest downloader selected")

        elif re.match(r"(http(s)?:\/\/)?(www\.)?(twitter\.com|x\.com)\/[A-Za-z0-9_]+", url):
            downloader = TwitterDownloader(url)
            logger.info("Twitter downloader selected")

        elif re.match(r"(http(s)?:\/\/)?(www\.)?(m\.)?((youtu\.be\/.+)|(youtube\.com\/.+))", url):
            downloader = YouTubeDownloader(url)
            logger.info("YouTube downloader selected")

        else:
            logger.warning(f"No downloader matched URL: {url}")
        
        return downloader
    
    except Exception as e:
        logger.exception(f'error in get_downloader: {e}')
