# region imports

from telethon.tl.functions.channels import GetParticipantRequest
from telethon.types import PeerUser, PeerChannel
from telethon.errors import UserNotParticipantError, ChatAdminRequiredError, ChannelPrivateError
from settings.database import SessionLocal
from typing import Optional
from models import ChannelModel, UserModel
from settings.client import client
from settings.config import CREATOR_USER_ID
from buttons.url_buttons import UrlButtons
from functions.translator import _, with_language


# endregion
async def check_join(user_id: int,
                     send_message: Optional[bool] = False) -> bool:

    with SessionLocal() as session:
        channels = session.query(ChannelModel).all()
        user = session.query(UserModel).filter_by(user_id=user_id).first()

        if not channels:
            return True

        not_joined = []

        for channel in channels:

            try:

                await client(
                    GetParticipantRequest(PeerChannel(channel.channel_id),
                                          PeerUser(int(user_id))))

            except UserNotParticipantError:
                not_joined.append(channel)

            except (ChatAdminRequiredError, ChannelPrivateError):
                with with_language(user.language_code if user else None):
                    try:
                        text = _("CHANNEL_DELETED").format(
                            channel_id=channel.channel_id,
                            channel_name=channel.channel_name,
                            channel_url=channel.channel_url)
                        await client.send_message(CREATOR_USER_ID, message=text)
                    except Exception as e:
                        print(e)

                session.delete(channel)

            except Exception as e:
                print(e)
                return True

        session.commit()

        if not not_joined:
            return True

        try:
            if send_message and not_joined:
                with with_language(user.language_code if user else None):
                    await client.send_message(PeerUser(user_id),
                                              _("JOIN_TO_CHANNELS"),
                                              buttons=await
                                              UrlButtons.channels_locked(
                                                  not_joined))
        except Exception as e:
            print("error in send message for join channel : ", e)
        finally:
            return False


async def check_user(user_id: int, send_message: Optional[bool] = True, checking_join: Optional[bool] = True) -> bool:

    with SessionLocal() as session:

        user = session.query(UserModel).filter_by(user_id=int(user_id)).first()
        if checking_join:
            is_joined = await check_join(user_id=user_id, send_message=send_message)

        if not user:
            user = UserModel(user_id=int(user_id))
            session.add(user)
            session.commit()
            if not checking_join:
                return False
            
            

        if checking_join and not is_joined:
            return False

        return True
