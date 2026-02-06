import os
from sqlalchemy.orm import sessionmaker, DeclarativeBase, mapped_column, Mapped
from sqlalchemy import create_engine


class Base(DeclarativeBase):
    id: Mapped[int] = mapped_column(primary_key=True)


from bot.settings.config import DEFAULT_ADMINS_USER_ID
from bot.models import *


POSTGRES_USER = os.getenv("POSTGRES_USER")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
POSTGRES_DB = os.getenv("POSTGRES_DB")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")

# SQLALCHEMY_DATABASE_URL = "sqlite:///./database.db"
SQLALCHEMY_DATABASE_URL = f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{DB_HOST}:{DB_PORT}/{POSTGRES_DB}"

# engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
engine = create_engine(SQLALCHEMY_DATABASE_URL, )


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)


def default_data() -> None:
    
    with SessionLocal() as session:

        for admin in DEFAULT_ADMINS_USER_ID:
            user = session.query(UserModel).filter_by(user_id=admin).first()
            if not user:
                session.add(UserModel(user_id=admin, is_admin=True))
            
        
        session.commit()
            