from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from app.auth.deps import require_author
from app.db import get_db
from app.models import FormattingProfile, ManuscriptVersion, Project, User
from app.schemas import FormattingProfileOut, ProjectCreate, ProjectDetail, ProjectOut, WorkType

router = APIRouter(tags=["projects"])


def _summary(p: Project, word_count: int) -> dict:
    return dict(project_id=p.project_id, title=p.title, work_type=p.work_type, description=p.description,
                status=p.status, word_count=word_count, created_at=p.created_at, updated_at=p.updated_at)


def _detail(p: Project, v: ManuscriptVersion) -> dict:
    return {**_summary(p, v.word_count), "version_number": v.version_number, "content": v.content}


@router.post("/projects", response_model=ProjectDetail, status_code=201)
def create_project(data: ProjectCreate, user: User = Depends(require_author), db: Session = Depends(get_db)):
    project = Project(author_id=user.user_id, title=data.title, work_type=data.work_type,
                      description=data.description, status="DRAFT")
    db.add(project)
    db.flush()
    version = ManuscriptVersion(project_id=project.project_id, version_number=1, content="",
                                word_count=0, change_note="Project created")
    db.add(version)
    db.commit()
    db.refresh(project)
    return _detail(project, version)


@router.get("/projects", response_model=list[ProjectOut])
def list_my_projects(user: User = Depends(require_author), db: Session = Depends(get_db)):
    latest = (select(ManuscriptVersion.project_id, func.max(ManuscriptVersion.version_number).label("v"))
              .group_by(ManuscriptVersion.project_id).subquery())
    rows = db.execute(
        select(Project, ManuscriptVersion.word_count)
        .outerjoin(latest, latest.c.project_id == Project.project_id)
        .outerjoin(ManuscriptVersion, and_(ManuscriptVersion.project_id == latest.c.project_id,
                                           ManuscriptVersion.version_number == latest.c.v))
        .where(Project.author_id == user.user_id)
        .order_by(Project.updated_at.desc())
    ).all()
    return [_summary(p, wc or 0) for p, wc in rows]


@router.get("/projects/{project_id}", response_model=ProjectDetail)
def get_project(project_id: int, user: User = Depends(require_author), db: Session = Depends(get_db)):
    # Ownership is part of the query. Someone else's project returns 404 (not 403),
    # so project ids cannot be probed.
    project = db.scalar(select(Project).where(Project.project_id == project_id,
                                              Project.author_id == user.user_id))
    if project is None:
        raise HTTPException(404, "Project not found")
    version = db.scalar(select(ManuscriptVersion).where(ManuscriptVersion.project_id == project_id)
                        .order_by(ManuscriptVersion.version_number.desc()).limit(1))
    return _detail(project, version)


@router.get("/formatting-profiles/{work_type}", response_model=FormattingProfileOut)
def get_formatting_profile(work_type: WorkType, user: User = Depends(require_author), db: Session = Depends(get_db)):
    fp = db.scalar(select(FormattingProfile).where(FormattingProfile.work_type == work_type))
    if fp is None:
        raise HTTPException(404, "No formatting profile found. Did you load database/schema.sql?")
    return fp
