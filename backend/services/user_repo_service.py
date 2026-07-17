from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.models.user_repo_model import UserRepo


def record_user_repo(db: Session, user_id: int, repo_name: str, repo_url: str):
    """
    Called after a successful /clone. If this user already has this repo
    in their history, just bump its timestamp (so it moves to the top of
    "recent") instead of creating a duplicate row.
    """
    existing = (
        db.query(UserRepo)
        .filter(UserRepo.user_id == user_id, UserRepo.repo_name == repo_name)
        .first()
    )

    if existing:
        existing.last_accessed = func.now()
    else:
        existing = UserRepo(user_id=user_id, repo_name=repo_name, repo_url=repo_url)
        db.add(existing)

    db.commit()


def get_user_repos(db: Session, user_id: int, limit: int = 10):
    return (
        db.query(UserRepo)
        .filter(UserRepo.user_id == user_id)
        .order_by(UserRepo.last_accessed.desc())
        .limit(limit)
        .all()
    )
