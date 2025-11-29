# region imports
from datetime import datetime, timedelta
from sqlalchemy import func
from telethon.events import CallbackQuery, StopPropagation
from buttons.inline_buttons import InlineButtonsData, InlineButtons
from functions.filters_functions import set_filter
from settings.client import client
from settings.database import SessionLocal
from models import UserModel, ChannelModel, MediaModel
from functions.translator import get_translation
# endregion

# region CallbackQuery Handlers

@client.on(event=CallbackQuery(data=InlineButtonsData.BOT_STATS, func=lambda e: set_filter(e, is_admin=True)))
async def bot_status(event: CallbackQuery.Event) -> None:
    try:
        lang_func = get_translation(user_id=event.sender_id).gettext

        with SessionLocal() as session:
            today = datetime.now().date()
            last_week = today - timedelta(weeks=1)
            last_month = today - timedelta(days=30)

            all_users = session.query(UserModel).count()
            users_today = session.query(UserModel).filter(func.date(UserModel.joined_datetime) == today).count()
            users_7day = session.query(UserModel).filter(last_week <= func.date(UserModel.joined_datetime), func.date(UserModel.joined_datetime) <= today).count()
            users_30day = session.query(UserModel).filter(last_month <= func.date(UserModel.joined_datetime), func.date(UserModel.joined_datetime) <= today).count()
            channels = session.query(ChannelModel).count()
            downloads_today = session.query(MediaModel).filter(func.date(MediaModel.downloaded_time) == today).count()

        bot_stats = lang_func("BOT_STATS").format(
            all_users=all_users, 
            channels=channels, 
            users_today=users_today, 
            users_7day=users_7day, 
            users_30day=users_30day,
            downloads_today=downloads_today,
        )
        await event.edit(bot_stats, buttons=InlineButtons.admin_panel(lang_func))

    finally:
        raise StopPropagation

# endregion
