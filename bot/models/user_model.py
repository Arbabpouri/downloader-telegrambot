from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column
from settings.database import Base


class UserModel(Base):
    __tablename__ = "users"
    user_id: Mapped[int] = mapped_column(unique=True)
    is_admin: Mapped[bool] = mapped_column(default=False)
    is_ban: Mapped[bool] = mapped_column(default=False)
    joined_datetime: Mapped[datetime] = mapped_column(default=datetime.now)
