from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth, authors, projects, workflow, tracker
from app.core.config import settings

app = FastAPI(title="Author Platform API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(authors.router)
app.include_router(projects.router)
app.include_router(workflow.router)
app.include_router(tracker.router)


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok"}
