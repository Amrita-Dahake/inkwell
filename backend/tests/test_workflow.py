import os

os.environ["DATABASE_URL"] = "sqlite:///./test.db"
os.environ["JWT_SECRET"] = "x" * 40

from fastapi.testclient import TestClient

from app.core.security import hash_password
from app.db import Base, SessionLocal, engine
from app.main import app
from app.models import User


def test_write_submit_review():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    c = TestClient(app)
    reg = c.post("/auth/register", json={"name": "A", "email": "a@example.com", "password": "password123"})
    author = {"Authorization": f"Bearer {reg.json()['access_token']}"}
    with SessionLocal() as db:
        db.add(User(name="Ed", email="ed@example.com", password_hash=hash_password("password123456"), role="ADMIN"))
        db.commit()
    log = c.post("/auth/login", json={"email": "ed@example.com", "password": "password123456", "role": "ADMIN"})
    admin = {"Authorization": f"Bearer {log.json()['access_token']}"}

    pid = c.post("/projects", json={"title": "T", "work_type": "POETRY"}, headers=author).json()["project_id"]
    url = f"/projects/{pid}"
    assert c.post(f"{url}/submit", headers=author).status_code == 400
    assert c.put(f"{url}/content", json={"content": "one two"}, headers=author).json()["word_count"] == 2
    assert c.post(f"{url}/submit", headers=author).status_code == 201
    assert c.put(f"{url}/content", json={"content": "three"}, headers=author).json()["version_number"] == 2
    item = c.get("/admin/submissions", headers=admin).json()[0]
    assert item["content"] == "one two"
    assert c.get("/admin/submissions", headers=author).status_code == 403
    review = f"/admin/submissions/{item['id']}/review"
    assert c.post(review, json={"status": "REJECTED"}, headers=admin).status_code == 400
    assert c.post(review, json={"status": "REVISION_REQUIRED", "feedback": "Tighten"}, headers=admin).status_code == 200
    assert c.get(f"{url}/feedback", headers=author).json()[0]["text"] == "Tighten"
    assert c.post(f"{url}/submit", headers=author).status_code == 201


def test_v2_admin_legacy_email_and_private_tracker():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    c = TestClient(app)
    with SessionLocal() as db:
        db.add(User(name="Admin", email="admin@inkwell.test", password_hash=hash_password("password123456"), role="ADMIN"))
        db.commit()
    assert c.post("/auth/login", json={"email":"admin@inkwell.test","password":"password123456","role":"AUTHOR"}).status_code == 401
    login=c.post("/auth/login",json={"email":"admin@inkwell.test","password":"password123456","role":"ADMIN"})
    assert login.status_code == 200
    assert login.json()["user"]["role"] == "ADMIN"
    def author(email):
        r=c.post("/auth/register",json={"name":"Writer","email":email,"password":"password123"})
        assert r.status_code==201
        return {"Authorization":"Bearer "+r.json()["access_token"]}
    a,b=author("a@example.com"),author("b@example.com")
    entry={"publisher":"Publisher","title":"Book","status":"SENT","sent_date":"2026-12-29","followup_date":"2027-01-29","notes":"Test"}
    r=c.post("/tracker",headers=a,json=entry)
    assert r.status_code == 201
    eid=r.json()["id"]
    assert c.get("/tracker",headers=b).json()==[]
    assert c.put(f"/tracker/{eid}",headers=b,json=entry).status_code==404
    assert c.delete(f"/tracker/{eid}",headers=b).status_code==404
    assert c.put(f"/tracker/{eid}",headers=a,json={**entry,"status":"ACCEPTED"}).json()["status"]=="ACCEPTED"
    pid=c.post("/projects",json={"title":"A story","work_type":"NOVEL"},headers=a).json()["project_id"]
    c.put(f"/projects/{pid}/content",json={"content":"Garden garden garden. A short test."},headers=a)
    mentor=c.post(f"/projects/{pid}/mentor",headers=a)
    assert mentor.status_code == 200 and "Local writing review" in mentor.json()["advice"]
    assert c.get(f"/projects/{pid}/versions",headers=a).json()[0]["version"] == 1
    assert c.get(f"/projects/{pid}/versions",headers=b).status_code == 404
    assert c.delete(f"/tracker/{eid}",headers=a).status_code==204


def test_v3_accounts_invites_recovery_and_sessions():
    from app.core.account_codes import issue,find_user
    from app.models import AuthCode
    from sqlalchemy import select
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    c=TestClient(app)
    email="author@example.com"
    editorial_email="editor@example.com"
    author=c.post("/auth/register",json={"name":"Author","email":email,"password":"password123"})
    assert author.status_code==201
    a={"Authorization":"Bearer "+author.json()["access_token"]}
    payload={"name":"Editor","email":editorial_email,"password":"editorpass123","code":"invalid-code-not-long-enough-for-real"}
    assert c.post("/auth/editorial-register",json=payload).status_code==400
    with SessionLocal() as db:
        invite=issue(db,"INVITE",editorial_email,"ADMIN");db.commit()
        assert db.scalar(select(AuthCode.digest))!=invite
    assert c.post("/auth/editorial-register",json={**payload,"email":"wrong@example.com","code":invite}).status_code==400
    editor=c.post("/auth/editorial-register",json={**payload,"code":invite})
    assert editor.status_code==201,editor.text
    assert editor.json()["user"]["role"]=="ADMIN"
    ed={"Authorization":"Bearer "+editor.json()["access_token"]}
    assert c.post("/auth/editorial-register",json={**payload,"code":invite}).status_code==400
    assert c.post("/auth/register",json={"name":"Second role","email":editorial_email,"password":"password123"}).status_code==409
    with SessionLocal() as db:
        overlap=issue(db,"INVITE",email,"ADMIN");db.commit()
    assert c.post("/auth/editorial-register",json={**payload,"email":email,"code":overlap}).status_code==409
    assert c.get("/admin/submissions",headers=a).status_code==403
    assert c.get("/admin/submissions",headers=ed).status_code==200
    assert c.post("/auth/login",json={"email":email,"password":"editorpass123","role":"AUTHOR"}).status_code==401
    assert c.post("/auth/login",json={"email":editorial_email,"password":"editorpass123","role":"ADMIN"}).status_code==200
    assert c.post("/auth/forgot-password",json={"email":email,"role":"AUTHOR"}).status_code==202
    with SessionLocal() as db:
        u=find_user(db,email,"AUTHOR")
        expired=issue(db,"RESET",email,"AUTHOR",u.user_id,minutes=-1);db.commit()
    reset={"email":email,"role":"AUTHOR","password":"newpassword123"}
    assert c.post("/auth/reset-password",json={**reset,"code":expired}).status_code==400
    with SessionLocal() as db:
        u=find_user(db,email,"AUTHOR")
        code=issue(db,"RESET",email,"AUTHOR",u.user_id);db.commit()
    assert c.post("/auth/reset-password",json={**reset,"role":"ADMIN","code":code}).status_code==400
    assert c.post("/auth/reset-password",json={**reset,"code":code}).status_code==200
    assert c.post("/auth/reset-password",json={**reset,"code":code}).status_code==400
    assert c.get("/auth/me",headers=a).status_code==401
    assert c.get("/auth/me",headers=ed).status_code==200
    assert c.post("/auth/login",json={"email":email,"role":"AUTHOR","password":"password123"}).status_code==401
    new=c.post("/auth/login",json={"email":email,"role":"AUTHOR","password":"newpassword123"})
    assert new.status_code==200
    newh={"Authorization":"Bearer "+new.json()["access_token"]}
    assert c.post("/auth/change-password",headers=newh,json={"current_password":"wrong","password":"another12345"}).status_code==400
    assert c.post("/auth/change-password",headers=newh,json={"current_password":"newpassword123","password":"another12345"}).status_code==200
    assert c.get("/auth/me",headers=newh).status_code==401
