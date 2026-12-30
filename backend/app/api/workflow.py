"""Writing, saving, submitting and reviewing."""
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.ai.mentor import advice, stats
from app.auth.deps import require_admin, require_author
from app.db import get_db
from app.models import Feedback, ManuscriptVersion, Project, Submission, User

router = APIRouter(tags=["workflow"])

# current status -> statuses an admin may move it to
NEXT = {
    "SUBMITTED": {"UNDER_REVIEW", "REVISION_REQUIRED", "APPROVED", "REJECTED"},
    "UNDER_REVIEW": {"REVISION_REQUIRED", "APPROVED", "REJECTED"},
    "APPROVED": {"READY_FOR_PUBLICATION"},
    "READY_FOR_PUBLICATION": {"PUBLISHED"},
}


class SaveIn(BaseModel):
    content: str = Field(max_length=2_000_000)
    new_version: bool = False


class ReviewIn(BaseModel):
    status: Literal["UNDER_REVIEW", "REVISION_REQUIRED", "APPROVED", "REJECTED",
                    "READY_FOR_PUBLICATION", "PUBLISHED"]
    feedback: str = Field(default="", max_length=5000)


def own_project(db: Session, project_id: int, user: User) -> Project:
    p = db.scalar(select(Project).where(Project.project_id == project_id,
                                        Project.author_id == user.user_id).with_for_update())
    if p is None:
        raise HTTPException(404, "Project not found")
    return p


def latest(db: Session, project_id: int) -> ManuscriptVersion:
    return db.scalar(select(ManuscriptVersion).where(ManuscriptVersion.project_id == project_id)
                     .order_by(ManuscriptVersion.version_number.desc()).limit(1))


@router.put("/projects/{project_id}/content")
def save(project_id: int, data: SaveIn, user: User = Depends(require_author), db: Session = Depends(get_db)):
    p = own_project(db, project_id, user)
    v = latest(db, project_id)
    if v.is_locked or data.new_version:  # submitted text is never overwritten
        v = ManuscriptVersion(project_id=project_id, version_number=v.version_number + 1)
        db.add(v)
    v.content, v.word_count = data.content, len(data.content.split())
    p.updated_at = func.now()
    db.commit()
    return {"version_number": v.version_number, "word_count": v.word_count}


@router.post("/projects/{project_id}/submit", status_code=201)
def submit(project_id: int, user: User = Depends(require_author), db: Session = Depends(get_db)):
    p = own_project(db, project_id, user)
    if p.status not in ("DRAFT", "REVISION_REQUIRED", "REJECTED"):
        raise HTTPException(409, "This project cannot be submitted in its current status")
    v = latest(db, project_id)
    if not v.content.strip():
        raise HTTPException(400, "Write something before submitting")
    v.is_locked, p.status = True, "SUBMITTED"
    db.add(Submission(project_id=project_id, version_id=v.version_id, author_id=user.user_id, status="SUBMITTED"))
    db.commit()
    return {"status": p.status}


@router.get("/projects/{project_id}/feedback")
def feedback(project_id: int, user: User = Depends(require_author), db: Session = Depends(get_db)):
    own_project(db, project_id, user)
    rows = db.scalars(select(Feedback).join(Submission, Submission.submission_id == Feedback.submission_id)
                      .where(Submission.project_id == project_id).order_by(Feedback.feedback_id.desc()))
    return [{"id": f.feedback_id, "text": f.feedback_text} for f in rows]


@router.get("/admin/submissions")
def submissions(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    rows = db.execute(select(Submission, Project.title, User.name, ManuscriptVersion.content)
                      .join(Project, Project.project_id == Submission.project_id)
                      .join(User, User.user_id == Submission.author_id)
                      .join(ManuscriptVersion, ManuscriptVersion.version_id == Submission.version_id)
                      .order_by(Submission.submission_id.desc()))
    return [{"id": s.submission_id, "title": title, "author": name, "status": s.status,
             "content": content, "submitted_at": s.submitted_at, "reviewed_at": s.reviewed_at, "next": sorted(NEXT.get(s.status, []))} for s, title, name, content in rows]


@router.post("/admin/submissions/{submission_id}/review")
def review(submission_id: int, data: ReviewIn, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    s = db.get(Submission, submission_id, with_for_update=True)
    if s is None:
        raise HTTPException(404, "Submission not found")
    if data.status not in NEXT.get(s.status, ()):
        raise HTTPException(409, f"Cannot move from {s.status} to {data.status}")
    note = data.feedback.strip()
    if data.status in ("REVISION_REQUIRED", "REJECTED") and not note:
        raise HTTPException(400, "Tell the author why")
    s.status, s.reviewed_at = data.status, func.now()
    db.get(Project, s.project_id).status = data.status
    if note:
        db.add(Feedback(submission_id=submission_id, admin_id=admin.user_id, feedback_text=note))
    db.commit()
    return {"status": s.status}


@router.post("/projects/{project_id}/mentor")
def mentor(project_id: int, cloud: bool = False, user: User = Depends(require_author), db: Session = Depends(get_db)):
    p = own_project(db, project_id, user)
    text, kind = latest(db, project_id).content, p.work_type
    db.commit()  # release the row lock before the slow AI call
    if not text.strip():
        raise HTTPException(400, "Write something first")
    return {"stats": stats(text), "advice": advice(text[:30000], kind, cloud)}


@router.get("/projects/{project_id}/versions")
def versions(project_id: int, user: User = Depends(require_author), db: Session = Depends(get_db)):
    own_project(db, project_id, user)
    rows = db.scalars(select(ManuscriptVersion).where(ManuscriptVersion.project_id == project_id)
                      .order_by(ManuscriptVersion.version_number.desc()))
    return [{"version": v.version_number, "words": v.word_count, "created_at": v.created_at,
             "locked": v.is_locked, "content": v.content} for v in rows]
