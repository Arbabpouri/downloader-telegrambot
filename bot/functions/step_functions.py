import redis
from pydantic import BaseModel
from typing import Any
from bot.settings.config import SESSION_NAME, REDIS_HOST, REDIS_DB, REDIS_PASSWORD, REDIS_PORT

class Permission(BaseModel):
    PART: int
    USER_ID: int | None = None
    EVENT: Any | None = None


class Parts:
    ADD_ADMIN = 0
    DELETE_ADMIN = 1
    SHOW_ADMINS = 2
    ADD_CHANNEL = 3
    DELETE_CHANNEL = 4
    SHOW_CHANNELS = 5
    SEND_TO_USER = 6
    SEND_TO_USERS = 7
    BAN_USER = 8
    UNBAN_USER = 9
    SHOW_USER_INFO = 10
    GET_MESSAGE = 11
    GET_MESSAGE_SEND_TO_USER = 12
    FORWARD_TO_USER = 13
    FORWARD_TO_USERS = 14
    GET_USER_FOR_REDUCE_BALANCE = 15
    GET_USER_FOR_INCREASE_BALANCE = 16
    GET_NUMBER_FOR_DEPOSIT_CARD = 17
    GET_MESSAGE_FORWARD_TO_USER = 18
    DOWNLOADING = 19
    SELECT_CHANNEL_REGION = 20

redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB, password=REDIS_PASSWORD)

class UserStep(BaseModel):
    step: int
    user_geted: int | None = None
    number_geted: int | float | None = None
    language: str | None = None


def set_step(user_id: int, step: int, user_geted: int | None = None, number_geted: int | float | None = None, language: str | None = None) -> None:
    data = {
        'step': step,
    }
    if user_geted:
        data['user_geted'] = user_geted
    
    if number_geted:
        data['number_geted'] = number_geted

    if language:
        data['language'] = language

    redis_client.hset(f'{SESSION_NAME}-{user_id}', mapping=data)


def delete_step(user_id: int) -> None:
    redis_client.delete(f'{SESSION_NAME}-{user_id}')


def get_user_step(user_id: int) -> UserStep | None:
    if data := redis_client.hgetall(f'{SESSION_NAME}-{user_id}'):
        data = {key.decode('utf-8'): value.decode('utf-8') for key, value in data.items()}
        return UserStep(**data)
    return None
