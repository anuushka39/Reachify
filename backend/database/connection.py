import os
from collections.abc import Generator

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

load_dotenv()

class Base(DeclarativeBase):
    """Base class for all SQLAlchemy database models."""
    pass


database_url = URL.create(  #safely handles passwords containing special characters.
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "3306")),
    database=os.getenv("DB_NAME", "reachify_db"),
    query={"charset": "utf8mb4"},
)

engine = create_engine(
    database_url,
    pool_pre_ping=True, #checks connections before using them.
    pool_recycle=1800,
)

SessionLocal = sessionmaker( #creates independent sessions for requests.
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)

def get_db() -> Generator[Session, None, None]: #ensures sessions are closed even when an endpoint fails.
    """Provide a database session for each API request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
