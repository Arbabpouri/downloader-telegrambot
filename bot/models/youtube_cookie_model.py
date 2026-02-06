from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Text
from bot.settings.database import Base


class YouTubeCookie(Base):
    __tablename__ = "youtube_cookie"
    youtube_cookie: Mapped[str] = mapped_column(Text, nullable=True, default=None)
