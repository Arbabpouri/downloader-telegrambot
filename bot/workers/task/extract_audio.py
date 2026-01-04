import os
import asyncio
from moviepy import VideoFileClip
import tempfile
from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer
from aiogram.types import FSInputFile
from aiogram.enums import ParseMode
from functions.step_functions import delete_step
from settings.logger import setup_logger
from settings.config import BOT_TOKEN, TELEGRAM_API_URL, MEDIA_CHANNEL, MEDIAS_FOLDER, TELEGRAM_API_URL_IS_LOCAL
from functions.translator import with_language, _

logger = setup_logger("Extract Audio")


def extract_audio_ffmpeg_python(video_path, output_audio_path) -> int | None:
    try:
        logger.info(f"FFmpeg starting: {video_path}")
        
        with VideoFileClip(video_path) as video:
            logger.info(f"FFmpeg extracting audio to: {output_audio_path}")
            with video.audio as audio:
                logger.info(f"Writing audio file to: {output_audio_path}")
                audio.write_audiofile(output_audio_path, codec='aac', logger=None)
                return int(audio.duration)
            
    except Exception as e:
        logger.exception(f"moviepy error : {e}")
    
    return None
    

async def _extract_audio(sender_id: int, chat_id: int, language_code: str, message_id: int, wait_message_id: int = None):
    try:

        client = None
        video_path = ""
        audio_path = ""

        tg_api_session = AiohttpSession()

        if TELEGRAM_API_URL_IS_LOCAL:
            tg_api_session.api = TelegramAPIServer(
                base=f"{TELEGRAM_API_URL}/bot{{token}}/{{method}}",
                file=f"{TELEGRAM_API_URL}/files/{{path}}",
                is_local=TELEGRAM_API_URL_IS_LOCAL
            )
        else:
            tg_api_session.api = TelegramAPIServer.from_base(TELEGRAM_API_URL)

        client = Bot(token=BOT_TOKEN, session=tg_api_session, default=DefaultBotProperties(parse_mode=ParseMode.HTML))

        channel = MEDIA_CHANNEL if str(MEDIA_CHANNEL).startswith('-100') else int("-100" + str(MEDIA_CHANNEL))
        message = await client.forward_message(
            chat_id=channel,
            from_chat_id=chat_id,
            message_id=message_id,
        )

        logger.info(f"Forwarded message id {message_id} to channel {channel}.")

        if not message.video:
            return
        
        with tempfile.NamedTemporaryFile(dir=MEDIAS_FOLDER, suffix=".mp4", delete=False) as temp_video_file:
            
            logger.info(f"Downloading video file id {message.video.file_id}.")
            
            video_path = temp_video_file.name
            file_id = message.video.file_id
            file = await client.get_file(file_id)
            logger.info(f"file geted : {file.file_path if file else None}")

            if not file and client:
                with with_language(language_code):
                    await client.send_message(chat_id, _("ERROR"))
                    return
            
            file_path = file.file_path
            
            if TELEGRAM_API_URL_IS_LOCAL and file_path.startswith("/var/lib/telegram-bot-api/"):
                relative_path = file_path.split("/var/lib/telegram-bot-api/")[-1]
                file_path = f"{TELEGRAM_API_URL}/files/{relative_path}"
            
            logger.info(f'Start Download for user_id: {sender_id} with file_id: {file_id} and file_path: {file_path}')
            await client.download_file(file_path, video_path)

        if not os.path.exists(video_path):
            logger.error(f"Failed to download video file id {message.video.file_id}.")
            return
                
        logger.info(f"Video downloaded to {video_path}.")
        audio_path = video_path.replace(".mp4", ".m4a")
        audio_duration = extract_audio_ffmpeg_python(video_path, audio_path)

        if audio_path and os.path.exists(audio_path):
            logger.info(f"Audio extracted to {audio_path}. Sending audio back to chat {chat_id}.")
            audio_file = FSInputFile(audio_path)
            await client.send_audio(
                chat_id=chat_id,
                audio=audio_file,
                duration=audio_duration,
                caption=message.caption,
                reply_to_message_id=message_id
            )
                
        await message.delete()

    except Exception as e:
        logger.exception(f"Error in _extract_audio: {e}")
        if client:
            with with_language(language_code):
                await client.send_message(chat_id, _("ERROR"))
        return None
    
    finally:
        delete_step(sender_id)

        if client and wait_message_id:
            try:
                await client.delete_message(chat_id, wait_message_id)
            except Exception as e:
                logger.exception(f"Error deleting wait message: {e}")

        if os.path.exists(video_path):
            os.remove(video_path)

        if os.path.exists(audio_path):
            os.remove(audio_path)

        try:
            await client.close()
        except:
            pass


def extract_audio(sender_id: int, chat_id: int, language_code: str, message_id: int, wait_message_id: int = None) -> None:

    logger.info(f"RQ Worker: Running extract audio task on message id: {message_id}")

    loop = asyncio.get_event_loop()
    loop.run_until_complete(
        _extract_audio(
            sender_id=sender_id,
            chat_id=chat_id,
            language_code=language_code,
            message_id=message_id,
            wait_message_id=wait_message_id
        )
    )
