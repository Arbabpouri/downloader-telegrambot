from telethon.events import NewMessage, CallbackQuery, StopPropagation
from telethon.custom import Message
from bot.buttons.inline_buttons import InlineButtonsData, InlineButtons
from bot.buttons.text_buttons import TextButtons
from bot.buttons.commands import Commands
from bot.settings.client import client
from bot.settings.database import SessionLocal
from bot.models.user_model import UserModel
from bot.functions.check_user import check_user, check_join
from bot.functions.step_functions import delete_step
from bot.functions.filters_functions import set_filter
from bot.functions.translator import _, with_user_language


# CallbackQuery handler, show send message panel
@client.on(event=CallbackQuery(func=lambda e: set_filter(e)))
async def check_user_inline(event: CallbackQuery.Event) -> None:
    with with_user_language(event.sender_id):
        data = str(event.data.decode())

        if data == InlineButtonsData.JOINED_IN_CHANNEL.decode():
            await event.delete()

        if data.startswith(InlineButtonsData.SELECT_LANGUAGE.decode()):
            with SessionLocal() as session:
                user = session.query(UserModel).filter_by(
                    user_id=event.sender_id).first()
                await check_user(event.sender_id, send_message=False)
                user = session.query(UserModel).filter_by(
                    user_id=event.sender_id).first()
                if user:
                    user.language_code = data.replace(
                        InlineButtonsData.SELECT_LANGUAGE.decode(), "")
                    session.commit()
                    with with_user_language(event.sender_id):
                        await event.answer(_("LANGUAGE_SELECTED"), alert=True)
                        await event.delete()
                        await client.send_message(
                            event.chat_id,
                            _("START_MENU"),
                            buttons=TextButtons.START_MENU())
            return

        if not await check_user(event.sender_id):
            raise StopPropagation

        if data == InlineButtonsData.JOINED_IN_CHANNEL.decode():
            await event.respond(_("START_MENU"))
            raise StopPropagation


# NewMessage handler, show send message panel
@client.on(event=NewMessage(
    incoming=True,
    func=lambda e: set_filter(e) or e.message.message == Commands.START))
async def check_user_text(event: Message) -> None:
    with with_user_language(event.sender_id):
        text = str(event.message.message)

        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(
                user_id=event.sender_id).first()
            if not user:
                user = UserModel(user_id=event.sender_id)
                session.add(user)
                session.commit()
                await client.send_message(
                    event.chat_id,
                    _("SETTINGS"),
                    buttons=InlineButtons.select_county())
                raise StopPropagation

        if not await check_join(event.sender_id, send_message=True):
            raise StopPropagation

        if text == Commands.START:

            delete_step(event.sender_id)

            await event.respond(_("START_MENU"),
                                buttons=TextButtons.START_MENU())
            raise StopPropagation
