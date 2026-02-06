# region imports

from telethon.events import NewMessage, CallbackQuery, StopPropagation, ChatAction
from telethon.custom import Message
from telethon.tl.functions.channels import GetFullChannelRequest
from telethon.types import Channel, PeerChannel
from bot.functions.step_functions import Parts, set_step, delete_step
from bot.buttons.inline_buttons import InlineButtons, InlineButtonsData
from bot.buttons.url_buttons import UrlButtons
from bot.functions.filters_functions import set_filter, get_user_step
from bot.settings.client import client
from bot.settings.database import SessionLocal
from bot.models.channel_model import ChannelModel
from bot.models.user_model import UserModel
from bot.functions.translator import _, with_user_language

# endregion

# region CallBackQuery Handlers


@client.on(event=CallbackQuery(data=InlineButtonsData.CHANNEL_PANEL, func=lambda e: set_filter(e, is_admin=True)))
async def channels_panel(event: CallbackQuery.Event) -> None:
    try:
        with with_user_language(event.sender_id):
            with SessionLocal() as session:
                channels = session.query(ChannelModel).all()
                await event.edit(_("SELECT"), buttons=await InlineButtons.channels_panel(channels=channels))
    except Exception as e:
        print(e)
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.ADD_CHANNEL, func=lambda e: set_filter(e, is_admin=True)))
async def add_channel_set_step(event: CallbackQuery.Event) -> None:
    try:
        with with_user_language(event.sender_id):
            set_step(user_id=event.sender_id, step=Parts.SELECT_CHANNEL_REGION)
            button = InlineButtons.select_county(data_func=InlineButtonsData.select_channel_region)
            button.append(InlineButtons.cancel_admin())
            await event.edit(_("SHOW_REGION"), buttons=button)
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(
        func=lambda e: set_filter(
            e,  
            data_or_text=InlineButtonsData.SELECT_CHANNEL_REGION.decode(), 
            startswith=InlineButtonsData.SELECT_CHANNEL_REGION.decode(),
            user_step=Parts.SELECT_CHANNEL_REGION
        )
    )
)
async def select_channel_region(event: CallbackQuery.Event) -> None:
    try:

        with with_user_language(event.sender_id):
            data = str(event.data.decode())
            language = data.replace(InlineButtonsData.SELECT_CHANNEL_REGION.decode(), '')
            set_step(user_id=event.sender_id, step=Parts.ADD_CHANNEL, language=language)
            await event.edit(_("ADD_CHANNEL"), buttons=InlineButtons.cancel_admin())
    except Exception as e:
        print(e)
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(func=lambda e: set_filter(e, is_admin=True, data_or_text=str(e.data.decode()), startswith=InlineButtonsData.DELETE_CHANNEL.decode())))
async def delete_channel(event: CallbackQuery.Event) -> None:
    try:
        with with_user_language(event.sender_id):

            channel_info = str(event.data.decode()).replace(InlineButtonsData.DELETE_CHANNEL.decode(), '')
            channel_info = channel_info.split('_')
            
            if len(channel_info) != 2:
                return
            
            channel_id, channel_region = channel_info

            if not channel_id.isdigit():
                return

            with SessionLocal() as session:
                channel = session.query(ChannelModel).filter_by(channel_id=channel_id, channel_region=channel_region).first()
                channels = session.query(ChannelModel).all()
                
                if channel:
                
                    session.delete(channel)
                    session.commit()
                    channels.remove(channel)
                
                    await event.edit(_("DELETED"), buttons=await InlineButtons.channels_panel(channels=channels))
                
                else:
                    await event.edit(_("ERROR"), buttons=await InlineButtons.channels_panel(channels=channels))
    except Exception as e:
        print(e)
    finally:
        raise StopPropagation


# endregion

# region NewMessage Handlers


@client.on(event=NewMessage( incoming=True, forwards=True, func=lambda e: set_filter(e, is_admin=True, user_step=Parts.ADD_CHANNEL)))
async def new_channel(event: Message) -> None:
    try:
        with with_user_language(event.sender_id):
            with SessionLocal() as session:
                channel = await event.forward.get_chat()
                if not isinstance(channel, Channel):
                    await event.reply(_("ADD_CHANNEL"))
                    return
                if not channel.admin_rights:
                    await event.reply(_("BOT_NOT_ADMIN"), buttons=InlineButtons.cancel_admin())
                    return
                user_step = get_user_step(event.sender_id)
                check_channel = session.query(ChannelModel).filter_by(channel_id=channel.id, channel_region=user_step.language).first()
                if not check_channel:
                    
                    channel_info = await client(GetFullChannelRequest(PeerChannel(int(channel.id))))
                    channel_add = ChannelModel(
                        channel_id=channel.id,
                        channel_name=channel.title,
                        channel_url=channel_info.full_chat.exported_invite.link,
                        channel_region=user_step.language
                    )
                    session.add(channel_add)
                    session.commit()
                    delete_step(user_id=event.sender_id)
                    channels = session.query(ChannelModel).all()
                    await event.reply(_("ADDED"), buttons=await InlineButtons.channels_panel(channels=channels))
                else:
                    await event.reply(_("CHANNEL_ALREADY_EXIST"))
    except Exception as e:
        with with_user_language(event.sender_id):
            add_channel_text = _("ADD_CHANNEL")
            error_text = _("ERROR")
            error_msg = f"{add_channel_text}\n\n{error_text}: \n{e}"
            await event.reply(error_msg, buttons=InlineButtons.cancel_admin())
        print(e)
    finally:
        raise StopPropagation

# endregion


# region ChatAction handlers

@client.on(ChatAction(func=lambda e: e.is_channel and e.user_left))
async def check_channel_lefts(event: ChatAction.Event) -> None:

    try:
        find_user = await event.get_user()
        
        if not find_user:
            return
        
        with with_user_language(find_user.id):
            
            with SessionLocal() as session:
                channel = session.query(ChannelModel).filter_by(channel_id=event.original_update.channel_id).first()
                if not channel:
                    return
        
                await client.send_message(
                    find_user.id, 
                    _("YOU_LEFT_FROM_CHANNEL").format(channel_name=channel.channel_name),
                    buttons=await UrlButtons.channels_locked([channel])
                )

    except Exception as e:
        print(e)
    finally:
        raise StopPropagation

# endregion
