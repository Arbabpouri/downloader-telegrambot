from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import BigInteger
from settings.database import Base


class MediaModel(Base):
    __tablename__ = "medias"
    
    url: Mapped[str] = mapped_column(index=True)
    channel_id: Mapped[int] = mapped_column(BigInteger(), nullable=False)
    post_id: Mapped[int] 
    downloaded_time: Mapped[datetime] = mapped_column(default=datetime.now, index=True)
