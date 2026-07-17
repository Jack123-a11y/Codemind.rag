from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from backend.database import Base


class UserRepo(Base):
    """
    Tracks which repos a user has cloned/indexed - this is PERSONAL data
    (your recent repos list), kept separate from the actual repo index
    itself (ChromaDB chunks), which stays SHARED across all users. Two
    users indexing the same public repo shouldn't duplicate the embedding
    work - but each user's own "recent repos" list is private to them.
    """
    __tablename__ = "user_repos"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    repo_name = Column(String, nullable=False)
    repo_url = Column(String, nullable=False)
    last_accessed = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
