from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth.deps import require_author
from app.db import get_db
from app.models import AuthorProfile, User
from app.schemas import ProfileOut, ProfileUpdate

router = APIRouter(prefix="/authors", tags=["authors"])


def _profile(db: Session, user: User) -> AuthorProfile:
    if user.profile is None:
        user.profile = AuthorProfile(user_id=user.user_id)
        db.add(user.profile)
        db.flush()
    return user.profile


@router.get("/me", response_model=ProfileOut)
def get_my_profile(user: User = Depends(require_author), db: Session = Depends(get_db)):
    p = _profile(db, user)
    db.commit()
    return p


@router.put("/me", response_model=ProfileOut)
def update_my_profile(data: ProfileUpdate, user: User = Depends(require_author), db: Session = Depends(get_db)):
    p = _profile(db, user)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(p, field, value)
    db.commit()
    return p
