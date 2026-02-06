# region imports
from datetime import datetime, timedelta
from sqlalchemy import func
from telethon.events import CallbackQuery, StopPropagation, NewMessage
from telethon.custom import Message
from bot.buttons.inline_buttons import InlineButtonsData, InlineButtons
from bot.buttons.commands import Commands
from bot.functions.filters_functions import set_filter
from bot.settings.client import client
from bot.settings.database import SessionLocal
from bot.models import UserModel, ChannelModel, MediaModel
from bot.functions.translator import _, with_user_language
# endregion

# region CallbackQuery Handlers


@client.on(event=CallbackQuery(data=InlineButtonsData.BOT_STATS, func=lambda e: set_filter(e, is_admin=True)))
async def bot_status(event: CallbackQuery.Event) -> None:
    try:
        with with_user_language(event.sender_id):
            with SessionLocal() as session:
                today = datetime.now().date()
                last_week = today - timedelta(weeks=1)
                last_month = today - timedelta(days=30)

                all_users = session.query(UserModel).count()
                users_today = session.query(UserModel).filter(func.date(UserModel.joined_datetime) == today).count()
                users_7day = session.query(UserModel).filter(last_week <= func.date(UserModel.joined_datetime),func.date(UserModel.joined_datetime) <= today).count()
                users_30day = session.query(UserModel).filter(last_month <= func.date(UserModel.joined_datetime),func.date(UserModel.joined_datetime) <= today).count()
                channels = session.query(ChannelModel).count()
                downloads_today = session.query(MediaModel).filter(func.date(MediaModel.downloaded_time) == today).count()

            bot_stats = _("BOT_STATS").format(
                all_users=all_users,
                channels=channels,
                users_today=users_today,
                users_7day=users_7day,
                users_30day=users_30day,
                downloads_today=downloads_today,
            )
            await event.edit(bot_stats, buttons=InlineButtons.admin_panel())

    finally:
        raise StopPropagation


# endregion

# region Message Handlers

@client.on(event=NewMessage(pattern=Commands.STATS, func=lambda e: set_filter(e, is_admin=True, is_group_chat=True)))
async def bot_stats(event: Message) -> None:
    try:
        with with_user_language(event.sender_id):
            with SessionLocal() as session:
                today = datetime.now().date()
                last_week = today - timedelta(weeks=1)
                last_month = today - timedelta(days=30)

                all_users = session.query(UserModel).count()
                users_today = session.query(UserModel).filter(func.date(UserModel.joined_datetime) == today).count()
                users_7day = session.query(UserModel).filter(last_week <= func.date(UserModel.joined_datetime),func.date(UserModel.joined_datetime) <= today).count()
                users_30day = session.query(UserModel).filter(last_month <= func.date(UserModel.joined_datetime),func.date(UserModel.joined_datetime) <= today).count()
                channels = session.query(ChannelModel).count()
                downloads_today = session.query(MediaModel).filter(func.date(MediaModel.downloaded_time) == today).count()

            bot_stats = _("BOT_STATS").format(
                all_users=all_users,
                channels=channels,
                users_today=users_today,
                users_7day=users_7day,
                users_30day=users_30day,
                downloads_today=downloads_today,
            )
            await event.reply(bot_stats)

    finally:
        raise StopPropagation

# endregion
