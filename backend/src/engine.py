from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

load_dotenv()

_engine = None


def get_engine():
    global _engine
    if _engine is None:
        DATABASE_URL = os.getenv("DATABASE_URL")
        if not DATABASE_URL:
            raise ValueError("Error: DATABASE_URL is empty...")
        _engine = create_engine(DATABASE_URL, echo=True)
    return _engine


DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL, echo=True) if DATABASE_URL else None
