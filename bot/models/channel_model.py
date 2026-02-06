from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import String, BigInteger
from sqlalchemy import UniqueConstraint
from bot.settings.database import Base
from bot.settings.config import DEFAULT_LANGUAGE

class ChannelModel(Base):
    __tablename__ = "channels"
    channel_id: Mapped[int] = mapped_column(BigInteger())
    channel_name: Mapped[str] = mapped_column(String(300))
    channel_url: Mapped[str] = mapped_column(String(350))
    channel_region: Mapped[str] = mapped_column(default=DEFAULT_LANGUAGE, nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "channel_id",
            "channel_region",
            name="uq_channel_id_region"
        ),
    )
