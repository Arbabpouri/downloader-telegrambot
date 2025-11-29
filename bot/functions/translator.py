from babel.support import Translations
from models.user_model import UserModel
from settings import database
import gettext

LANGUAGES = ['en', 'az', 'be', 'fa', 'hi', 'id', 'kk', 'pt', 'ru', 'uk', 'uz']

translations = {}

for LANG in LANGUAGES:
    translations[LANG] = gettext.translation(
        domain="messages", 
        localedir="locales", 
        languages=[LANG],
        fallback=True
    )


def get_translation(lang=None, user_id: int | None = None):
    try:

        if not lang and user_id:
            with database.SessionLocal() as session:
                user = session.query(UserModel).filter_by(user_id=user_id).first()
                lang = user.language_code
        
        return translations[lang]

    except:
        return translations[LANGUAGES[0]]

_ = lambda text: text

