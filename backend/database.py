from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# SQLite for now - a single file on disk, zero setup, perfect for a
# learning/portfolio project. Swapping to Postgres later means changing
# only this one URL string - nothing else in the auth code needs to
# change, since SQLAlchemy abstracts the actual database engine away.
DATABASE_URL = "sqlite:///./data/app.db"

engine = create_engine(
    DATABASE_URL,
    # SQLite-specific: by default it only allows the thread that created
    # a connection to use it, but FastAPI can handle a request on a
    # different thread than the one that opened the connection. This
    # disables that restriction safely for our use case.
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    A FastAPI dependency - yields a database session for one request,
    then always closes it afterward (even if the request raised an
    error), so connections don't leak over time.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
