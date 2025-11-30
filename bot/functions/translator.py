from models.user_model import UserModel
from settings import database
import gettext
from contextvars import ContextVar
from contextlib import contextmanager

LANGUAGES = ['en', 'az', 'be', 'fa', 'hi', 'id', 'kk', 'pt', 'ru', 'uk', 'uz']
DEFAULT_LANGUAGE = 'en'

translations = {}

for LANG in LANGUAGES:
    translations[LANG] = gettext.translation(domain="messages",
                                             localedir="locales",
                                             languages=[LANG],
                                             fallback=True)

_language_context: ContextVar[str | None] = ContextVar('language',
                                                       default=None)


def get_translation(lang=None, user_id: int | None = None):
    if not lang and user_id:
        try:
            with database.SessionLocal() as session:
                user = session.query(UserModel).filter_by(
                    user_id=user_id).first()
                if user and user.language_code:
                    lang = user.language_code
        except Exception:
            lang = None

    if not lang or not isinstance(lang, str) or lang not in LANGUAGES:
        lang = DEFAULT_LANGUAGE

    return translations.get(lang, translations[DEFAULT_LANGUAGE])


def _(text: str) -> str:
    lang = _language_context.get()
    if lang and lang in LANGUAGES:
        translation = translations.get(lang, translations[DEFAULT_LANGUAGE])
        return translation.gettext(text)
    return translations[DEFAULT_LANGUAGE].gettext(text)


@contextmanager
def with_language(lang: str | None):
    if lang and lang not in LANGUAGES:
        lang = DEFAULT_LANGUAGE
    token = _language_context.set(lang or DEFAULT_LANGUAGE)
    try:
        yield
    finally:
        _language_context.reset(token)


@contextmanager
def with_user_language(user_id: int | None):
    lang = None
    if user_id:
        try:
            with database.SessionLocal() as session:
                user = session.query(UserModel).filter_by(
                    user_id=user_id).first()
                if user and user.language_code:
                    lang = user.language_code
        except Exception:
            lang = None

    if not lang or lang not in LANGUAGES:
        lang = DEFAULT_LANGUAGE

    token = _language_context.set(lang)
    try:
        yield
    finally:
        _language_context.reset(token)
