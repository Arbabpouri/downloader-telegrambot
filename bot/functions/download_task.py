import re
import os
import asyncio
import shortuuid
from telethon.types import PeerChannel, DocumentAttributeVideo
from telethon.errors import WebpageCurlFailedError, WebpageMediaEmptyError, MediaEmptyError, ExternalUrlInvalidError
from functions.step_functions import set_step, delete_step, Parts
from settings.strings import media_downloaded, MEDIA_NOT_FOUND, ERROR, UPLOADING, PLEASE_WAIT, DELETE_MEDIA_WARN
from settings.database import SessionLocal
from settings.config import MEDIA_CHANNEL, DELETE_MEDIA_TIME_LIMIT, API_HASH, API_ID, BOT_TOKEN
from models.medias_model import MediaModel
from downloaders.instagram import  InstagramDownloaderV2
from downloaders.soundcloud import SoundCloudDownloader
from downloaders.tiktok import TikTokDownloader
from downloaders.pinterest import PinterestDownloader
from downloaders.twitter import TwitterDownloader
from downloaders.youtube import YouTubeDownloader
from telethon import TelegramClient


async def _download_task(
    sender_id: int,
    chat_id: int,
    url: str,
    reply_to_message_id: int,
    wait_message_id: int
) -> None:
    try:

        is_delete = False
        media_sended = None
        medias = None
        
        session_name = fr"/tmp/download_t_{shortuuid.uuid()[:8]}"
        client = TelegramClient(session=session_name, api_id=API_ID, api_hash=API_HASH)
        client.parse_mode = 'html'
        await client.start(bot_token=BOT_TOKEN)
        

        if re.match(r"(http(s)?:\/\/)?(www\.)?(instagram\.com\/.+)", url):
            downloader = InstagramDownloaderV2(url)

        elif re.match(r"https?://(?:www\.)?(?:m\.|on\.)?soundcloud\.com/[^\s]+", url):
            downloader = SoundCloudDownloader(url)
        
        elif re.match(r"(((http(s?):\/\/)?)?(www)?(\.)?(vm|vt)?(\.)tiktok.com\/.*)", url):
            downloader = TikTokDownloader(url)

        elif re.match(r"((http(s)?:\/\/))?(www\.)?(?:[\w-]+\.)*(?:pinterest\.[a-z.]+\/pin\/[\w\-\/]+|pinterest\.[a-z.]+\/[\w.-]+\/[\w.-]+|pinterest\.[a-z.]+\/[\w.-]+|pin\.it\/[\w]+)", url):
            downloader = PinterestDownloader(url)

        elif re.match(r"(http(s)?:\/\/)?(www\.)?(twitter\.com|x\.com)\/[A-Za-z0-9_]+", url):
            downloader = TwitterDownloader(url)
            is_delete = True

        elif re.match(r"(http(s)?:\/\/)?(www\.)?(m\.)?((youtu\.be\/.+)|(youtube\.com\/.+))", url):
            downloader = YouTubeDownloader(url)

        else:
            return

        set_step(sender_id, Parts.DOWNLOADING)

        medias = await downloader.get_medias()

        if not medias:
            await client.send_message(chat_id, MEDIA_NOT_FOUND, reply_to=reply_to_message_id)

        elif medias.STATUS is None:
            await client.send_message(chat_id, MEDIA_NOT_FOUND, reply_to=reply_to_message_id)
        
        elif medias.STATUS is False:
            await client.send_message(chat_id, ERROR, reply_to=reply_to_message_id)

        else:

            for index, media in enumerate(medias.MEDIAS):
                
                try:

                    if media.duration and media.width and media.height:
                        document_attrs = [
                            DocumentAttributeVideo(
                                duration=float(media.duration),
                                w=media.width,
                                h=media.height,
                                supports_streaming=True
                            )
                        ]
                    else:
                        document_attrs = None

                    media_sended = None
                    uploading_message = await client.send_message(chat_id, UPLOADING)
                    caption = media_downloaded(medias.TITLE, medias.DESCRIPTION)

                    if media.download_url:

                        media_sended = await client.send_file(
                            chat_id, 
                            file=media.download_url, 
                            caption=caption, 
                            reply_to=reply_to_message_id,
                            supports_streaming=True,
                            attributes=document_attrs
                        )
                    
                    else:
                        
                        if media.media_path:
                            media_path = media.media_path
                        else:
                            media_path = await downloader.download_media(index=index)

                        if media_path:
                            media_path = media_path.media_path
                        else:
                            continue

                        media_sended = await client.send_file(
                            chat_id, 
                            file=media_path, 
                            caption=caption, 
                            reply_to=reply_to_message_id,
                            supports_streaming=True,
                        )

                except (WebpageCurlFailedError, WebpageMediaEmptyError, MediaEmptyError, ExternalUrlInvalidError):

                    if media.media_path:
                        media_path = media.media_path
                    else:
                        media_path = await downloader.download_media(index=index)

                        if media_path:
                            media_path = media_path.media_path
                        else:
                            continue

                    media_sended = await client.send_file(
                        chat_id, 
                        file=media_path, 
                        caption=caption, 
                        reply_to=reply_to_message_id,
                        attributes=document_attrs
                    )

                except Exception as e:

                    print('error in download_media handler :', e, f'for : {url}')

                finally:

                    if uploading_message:
                        await uploading_message.delete()

                    if media_sended:

                        try:
                            
                            saved_media = await client.send_message(PeerChannel(MEDIA_CHANNEL), message=media_sended)

                            if saved_media:
                                
                                with SessionLocal() as session:

                                    media_model = MediaModel(
                                        url=url,
                                        channel_id=MEDIA_CHANNEL,
                                        post_id=saved_media.id,
                                    )

                                    session.add(media_model)
                                    session.commit()

                        except:
                            pass


    except Exception as e:
        print(e)

    finally:

        delete_step(sender_id)

        if wait_message_id:
            await client.delete_messages(chat_id, wait_message_id)
        
        if is_delete and media_sended:
            
            try:
                await client.send_message(chat_id, DELETE_MEDIA_WARN, reply_to=media_sended.id)
                await asyncio.sleep(DELETE_MEDIA_TIME_LIMIT)
                await media_sended.delete()
            except:
                pass
        
        if isinstance(downloader, YouTubeDownloader):
            downloader.remove_cookie()

        if medias and medias.STATUS is True:

            for media in downloader.medias.MEDIAS:

                try:

                    if media.media_path and os.path.exists(media.media_path):
                        os.remove(media.media_path)
                
                except:
                    pass
        try:
            await client.disconnect()
        except:
            pass
        if os.path.exists(fr"{session_name}.session"):
            os.remove(fr"{session_name}.session")


def download_task(
    sender_id: int,
    chat_id: int,
    url: str,
    reply_to_message_id: int,
    wait_message_id: int
) -> None:
    loop = asyncio.get_event_loop()
    loop.run_until_complete(
        _download_task(
            sender_id=sender_id,
            chat_id=chat_id,
            url=url,
            reply_to_message_id=reply_to_message_id,
            wait_message_id=wait_message_id
        )
    )