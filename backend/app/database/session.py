from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.config import settings


# Create a synchronous SQLAlchemy engine and session factory.
# For production this points at the configured database; tests may override
# DATABASE_URL via environment to use sqlite in-memory.
engine = create_engine(settings.sqlalchemy_database_url, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
