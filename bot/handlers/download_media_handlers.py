import re
import os
import asyncio
from telethon.types import PeerChannel
from telethon.events import NewMessage, StopPropagation
from telethon.custom import Message
from telethon.tl.functions.messages import SetTypingRequest
from telethon.tl.types import SendMessageUploadDocumentAction
from telethon.errors import WebpageCurlFailedError, WebpageMediaEmptyError, MediaEmptyError, ExternalUrlInvalidError, UserBlockedError, UserIsBlockedError
from functions.filters_functions import set_filter
from functions.check_user import check_join
from functions.step_functions import set_step, delete_step, Parts
from settings.strings import media_downloaded, MEDIA_NOT_FOUND, ERROR, UPLOADING, PLEASE_WAIT, DELETE_MEDIA_WARN, PLEASE_START_BOT
from settings.client import client
from settings.database import SessionLocal, UserModel
from settings.config import MEDIA_CHANNEL, DELETE_MEDIA_TIME_LIMIT
from models.medias_model import MediaModel
from downloaders.instagram import InstagramDownloader, InstagramDownloaderV2
from downloaders.soundcloud import SoundCloudDownloader
from downloaders.tiktok import TikTokDownloader
from downloaders.pinterest import PinterestDownloader
from downloaders.twitter import TwitterDownloader

# region NewMessage Handlers

@client.on(event=NewMessage(incoming=True, func=lambda e: set_filter(e, is_private_chat=True, is_group_chat=True), pattern=r"(http(s)?:\/\/)?(www\.)?"))
async def download_media(event: Message) -> None:

    try:

        try:

            if event.is_group:
                with SessionLocal() as session:
                    user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
                    if user:
                        if not await check_join(event.sender_id, send_message=True):
                            return
                    else:
                        await event.reply(PLEASE_START_BOT)
                        return

        except (UserBlockedError, UserIsBlockedError):
            await event.reply(PLEASE_START_BOT)
            return
        except Exception as e:
            print(e)
            return

        url = event.message.message
        is_delete = False
        media_sended = None
        medias = None
        wait_message = None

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
        
        else:
            return

        wait_message = await event.reply(PLEASE_WAIT)
        set_step(event.sender_id, Parts.DOWNLOADING)

        with SessionLocal() as session:

            medias_saved = session.query(MediaModel).filter_by(url=url).all()

            if medias_saved:

                for media in medias_saved:

                    get_media = await client.get_messages(PeerChannel(media.channel_id), ids=media.post_id)

                    if not get_media:
                        for media in medias_saved:
                            session.delete(media)
                        session.commit()
                        break

                    await client(SetTypingRequest(event.chat, action=SendMessageUploadDocumentAction(1)))
                    media_sended = await client.send_message(event.chat_id, message=get_media, reply_to=event.message)
                
                else:
                    return

        medias = await downloader.get_medias()

        if not medias:
            await event.reply(MEDIA_NOT_FOUND)

        elif medias.STATUS is None:
            await event.reply(MEDIA_NOT_FOUND)
        
        elif medias.STATUS is False:
            await event.reply(ERROR)

        else:

            for index, media in enumerate(medias.MEDIAS):
                
                try:

                    media_sended = None
                    uploading_message = await client.send_message(event.chat_id, UPLOADING)
                    caption = media_downloaded(medias.TITLE, medias.DESCRIPTION)
                    await client(SetTypingRequest(event.chat, action=SendMessageUploadDocumentAction(10)))

                    if media.download_url:

                        media_sended = await client.send_file(
                            event.chat_id, 
                            file=media.download_url, 
                            caption=caption, 
                            reply_to=event.message,
                            supports_streaming=True,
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
                            event.chat_id, 
                            file=media_path, 
                            caption=caption, 
                            reply_to=event.message,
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
                        event.chat_id, 
                        file=media_path, 
                        caption=caption, 
                        reply_to=event.message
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

        delete_step(event.sender_id)

        if wait_message:
            await wait_message.delete()
        
        if is_delete and media_sended:
            
            try:
                await client.send_message(event.chat_id, DELETE_MEDIA_WARN, reply_to=media_sended.id)
                await asyncio.sleep(DELETE_MEDIA_TIME_LIMIT)
                await media_sended.delete()
            except:
                pass

        if medias and medias.STATUS is True:

            for media in downloader.medias.MEDIAS:

                try:

                    if media.media_path and os.path.exists(media.media_path):
                        os.remove(media.media_path)
                
                except:
                    pass

        raise StopPropagation

# endregion
