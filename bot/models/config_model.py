from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Text, String
from settings.database import Base
from settings.config import ConfigVariableChangable
from settings.strings import StringsVariableChangable


class ConfigsModel(Base):
    __tablename__ = "configs"
    start_menu_text: Mapped[str] = mapped_column(Text, default=StringsVariableChangable.START_MENU)
    support_channel_url: Mapped[str] = mapped_column(String(300), default=ConfigVariableChangable.SUPPORT_CHANNEL_URL)
    message_to_support_text: Mapped[str] = mapped_column(Text, default=StringsVariableChangable.MESSAGE_TO_SUPPORT_TEXT)
    help_text: Mapped[str] = mapped_column(Text, default=StringsVariableChangable.HELP)
    rules_text: Mapped[str] = mapped_column(Text, default=StringsVariableChangable.RULES)
    youtube_cookie: Mapped[str] = mapped_column(Text, nullable=True, default=None)
