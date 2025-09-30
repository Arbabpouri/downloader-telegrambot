from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column
from settings.database import Base


class MediaModel(Base):
    __tablename__ = "medias"
    
    url: Mapped[str]
    channel_id: Mapped[int]
    post_id: Mapped[int] 
    downloaded_time: Mapped[datetime] = mapped_column(default=datetime.now)
