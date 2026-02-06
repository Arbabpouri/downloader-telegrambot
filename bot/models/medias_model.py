from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import BigInteger, Text
from bot.settings.database import Base


class MediaModel(Base):
    __tablename__ = "medias"
    
    url: Mapped[str] = mapped_column(index=True)
    channel_id: Mapped[int] = mapped_column(BigInteger(), nullable=False)
    post_id: Mapped[int]
    media_code: Mapped[str] = mapped_column(nullable=True, default=None, index=True)
    media_title: Mapped[str] = mapped_column(Text, nullable=True, default=None)
    media_caption: Mapped[str] = mapped_column(Text, nullable=True, default=None)
    downloaded_time: Mapped[datetime] = mapped_column(default=datetime.now, index=True)
    media_quality: Mapped[str] = mapped_column(default=None, nullable=True)
