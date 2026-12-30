"""One server for both: the API under /api, the built interface everywhere else."""
from pathlib import Path
from collections import OrderedDict
from time import monotonic

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse

from app.main import app

DIST = (Path(__file__).parents[2] / "frontend" / "dist").resolve()
site = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
site.mount("/api", app)

# Simple per-process auth throttle. Not a substitute for production rate limiting.
attempts = OrderedDict()

@site.middleware("http")
async def demo_protection(request: Request, call_next):
    if request.method == "POST" and request.url.path in {
        "/api/auth/login", "/api/auth/register", "/api/auth/editorial-register",
        "/api/auth/forgot-password", "/api/auth/reset-password",
    }:
        now = monotonic()
        while attempts and next(iter(attempts.values()))[0] + 60 <= now:
            attempts.popitem(last=False)
        key = request.client.host if request.client else "unknown"
        start, count = attempts.get(key, (now, 0))
        if count >= 25:
            return JSONResponse({"detail": "Too many attempts. Please try again later."}, status_code=429)
        if key not in attempts and len(attempts) >= 10000:
            return JSONResponse({"detail": "Please try again later."}, status_code=429)
        attempts[key] = (start, count + 1)
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response



@site.get("/{path:path}")
def page(path: str):
    f = (DIST / path).resolve()
    return FileResponse(f if f.is_file() and f.is_relative_to(DIST) else DIST / "index.html")
