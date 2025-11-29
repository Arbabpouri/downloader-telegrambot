# region imports

from telethon.events import NewMessage, CallbackQuery, StopPropagation
from telethon.custom import Message
from telethon.tl.functions.channels import GetFullChannelRequest
from telethon.types import Channel, PeerChannel
from functions.step_functions import Parts, set_step, delete_step
from buttons.inline_buttons import InlineButtons, InlineButtonsData
from functions.filters_functions import set_filter
from settings.client import client
from settings.database import SessionLocal
from models.channel_model import ChannelModel
from models.user_model import UserModel
from functions.translator import get_translation

# endregion


# region CallBackQuery Handlers

@client.on(event=CallbackQuery(data=InlineButtonsData.CHANNEL_PANEL, func=lambda e: set_filter(e, is_admin=True)))
async def channels_panel(event: CallbackQuery.Event) -> None:
    try:
        lang_func = get_translation(user_id=event.sender_id).gettext
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            lang_func = get_translation(lang=user.language_code).gettext

            channels = session.query(ChannelModel).all()
            await event.edit(lang_func("SELECT"), buttons=await InlineButtons.channels_panel(channels=channels, lang_func=lang_func))
    except Exception as e:
        print(e)
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.ADD_CHANNEL, func=lambda e: set_filter(e, is_admin=True)))
async def add_channel_set_step(event: CallbackQuery.Event) -> None:
    try:
        lang_func = get_translation(user_id=event.sender_id).gettext
        set_step(user_id=event.sender_id, step=Parts.ADD_CHANNEL)
        await event.edit(lang_func("ADD_CHANNEL"), buttons=InlineButtons.cancel_admin(lang_func))
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(func=lambda e: set_filter(e, is_admin=True, data_or_text=str(e.data.decode()), startswith=InlineButtonsData.DELETE_CHANNEL.decode())))
async def delete_channel(event: CallbackQuery.Event) -> None:
    try:
        
        channel_id = int(str(event.data.decode()).replace(InlineButtonsData.DELETE_CHANNEL.decode(), ''))
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            lang_func = get_translation(lang=user.language_code).gettext
            channel = session.query(ChannelModel).filter_by(channel_id=channel_id).first()
            channels = session.query(ChannelModel).all()
            if channel:
                session.delete(channel)
                session.commit()
                channels.remove(channel)
                await event.edit(lang_func("DELETED"), buttons=await InlineButtons.channels_panel(channels=channels, lang_func=lang_func))
            else:
                await event.edit(lang_func("ERROR"), buttons=await InlineButtons.channels_panel(channels=channels, lang_func=lang_func))
    except Exception as e:
        print(e)
    finally:
        raise StopPropagation

# endregion


# region NewMessage Handlers

@client.on(event=NewMessage(incoming=True, forwards=True, func=lambda e: set_filter(e, is_admin=True, user_step=Parts.ADD_CHANNEL)))
async def new_channel(event: Message) -> None:
    try:
        
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            lang_func = get_translation(lang=user.language_code).gettext
            channel = await event.forward.get_chat()
            if not isinstance(channel, Channel):
                await event.reply(lang_func("ADD_CHANNEL"))
                return
            if not channel.admin_rights:
                await event.reply(lang_func("BOT_NOT_ADMIN"), buttons=InlineButtons.cancel_admin(lang_func))
                return
            check_channel = session.query(ChannelModel).filter_by(channel_id=channel.id).first()
            if not check_channel:
                channel_info = await client(GetFullChannelRequest(PeerChannel(int(channel.id))))
                channel_add = ChannelModel(
                    channel_id=channel.id,
                    channel_name=channel.title,
                    channel_url=channel_info.full_chat.exported_invite.link
                )
                session.add(channel_add)
                session.commit()
                delete_step(user_id=event.sender_id)
                channels = session.query(ChannelModel).all()
                await event.reply(lang_func("ADDED"), buttons=await InlineButtons.channels_panel(channels=channels, lang_func=lang_func))
            else:
                await event.reply(lang_func("CHANNEL_ALREADY_EXIST"))
    except Exception as e:
        add_channel_text = lang_func("ADD_CHANNEL")
        error_text = lang_func("ERROR")
        error_msg = f"{add_channel_text}\n\n{error_text}: \n{e}"
        await event.reply(error_msg, buttons=InlineButtons.cancel_admin(lang_func))
    finally:
        raise StopPropagation

# endregion
