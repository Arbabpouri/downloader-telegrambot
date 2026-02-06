import os
import gettext
from contextvars import ContextVar
from contextlib import contextmanager
from bot.settings.database import SessionLocal
from bot.settings.logger import setup_logger
from bot.settings.config import DEFAULT_LANGUAGE
from bot.models.user_model import UserModel

logger = setup_logger(__name__)

LANGUAGES = ['en', 'az', 'be', 'fa', 'hi', 'id', 'kk', 'pt', 'ru', 'uk', 'uz', 'ku', 'tr', 'ar']

if not LANGUAGES:
    raise ValueError("LANGUAGES list is empty!")

if DEFAULT_LANGUAGE not in LANGUAGES:
    DEFAULT_LANGUAGE = LANGUAGES[0]

SELECT_LANGUAGE = {
    "en": "English 🇬🇧",
    "fa": "فارسی 🇮🇷",
    "ru": "Русский 🇷🇺",
    "hi": "हिन्दी 🇮🇳",
    "uz": "O'zbek 🇺🇿",
    "pt": "Português 🇧🇷",
    "uk": "Українська 🇺🇦",
    "kk": "Қазақша 🇰🇿",
    "be": "Беларуская 🇧🇾",
    "az": "Azərbaycan 🇦🇿",
    "id": "Bahasa Indonesia 🇮🇩",
    "ku": "کوردی ☀️",
    "tr": "Türkçe 🇹🇷",
    "ar": "العربية 🇸🇦"
}

_translator_dir = os.path.dirname(os.path.abspath(__file__))
_locales_dir = os.path.normpath(os.path.join(_translator_dir, '..', 'locales'))

if not os.path.exists(_locales_dir):
    raise RuntimeError(f"Locales directory not found: {_locales_dir}")

translations = {}

for LANG in LANGUAGES:
    try:
        translations[LANG] = gettext.translation(
            domain="messages", 
            localedir=_locales_dir, 
            languages=[LANG], 
            fallback=True
        )
    except Exception as e:
        logger.exception(f"Warning: Failed to load translations for language '{LANG}'", exc_info=e)
        translations[LANG] = gettext.NullTranslations()

_language_context: ContextVar[str | None] = ContextVar('language', default=None)


def get_translation(lang=None, user_id: int | None = None):
    if not lang and user_id:
        try:
            with SessionLocal() as session:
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
            with SessionLocal() as session:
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
