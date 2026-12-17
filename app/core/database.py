from os import getenv
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker,declarative_base

from app.core.config import settings

engine = create_engine(settings.DATABASE_URL)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()

#
def get_db():#ouvre la session pour chaque requete
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()