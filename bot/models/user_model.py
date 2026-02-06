from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import BigInteger
from bot.settings.database import Base


class UserModel(Base):
    __tablename__ = "users"
    user_id: Mapped[int] = mapped_column(BigInteger(), unique=True)
    is_admin: Mapped[bool] = mapped_column(default=False, index=True)
    is_ban: Mapped[bool] = mapped_column(default=False, index=True)
    joined_datetime: Mapped[datetime] = mapped_column(default=datetime.now, index=True)

    language_code: Mapped[str] = mapped_column(server_default='en', nullable=False)
