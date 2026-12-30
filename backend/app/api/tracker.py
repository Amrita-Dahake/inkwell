from datetime import date
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.auth.deps import require_author
from app.db import get_db
from app.models import ExternalSubmission, User

router = APIRouter(prefix="/tracker", tags=["tracker"])
class Entry(BaseModel):
    publisher: str = Field(min_length=1, max_length=200)
    title: str = Field(min_length=1, max_length=255)
    status: Literal["PLANNED","SENT","AWAITING_REPLY","ACCEPTED","REJECTED","WITHDRAWN"] = "PLANNED"
    sent_date: date | None = None
    followup_date: date | None = None
    notes: str = Field(default="", max_length=3000)

def payload(e):
    return e.model_dump(mode="json")
def output(row):
    return {k:getattr(row,k) for k in ("id","publisher","title","status","sent_date","followup_date","notes")}
def own(id, user, db):
    row = db.scalar(select(ExternalSubmission).where(ExternalSubmission.id==id, ExternalSubmission.author_id==user.user_id))
    if row is None: raise HTTPException(404,"Entry not found")
    return row

@router.get("")
def items(user:User=Depends(require_author),db:Session=Depends(get_db)):
    return [output(r) for r in db.scalars(select(ExternalSubmission).where(ExternalSubmission.author_id==user.user_id).order_by(ExternalSubmission.id.desc()))]
@router.post("",status_code=201)
def create(data:Entry,user:User=Depends(require_author),db:Session=Depends(get_db)):
    row=ExternalSubmission(author_id=user.user_id,**payload(data));db.add(row);db.commit();db.refresh(row);return output(row)
@router.put("/{id}")
def update(id:int,data:Entry,user:User=Depends(require_author),db:Session=Depends(get_db)):
    row=own(id,user,db)
    for k,v in payload(data).items(): setattr(row,k,v)
    db.commit();return output(row)
@router.delete("/{id}",status_code=204)
def delete(id:int,user:User=Depends(require_author),db:Session=Depends(get_db)):
    db.delete(own(id,user,db));db.commit()
