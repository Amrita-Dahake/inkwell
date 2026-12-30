"""Start Inkwell:  python run.py      Create an admin:  python run.py admin"""
import os
import secrets
import sys
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
os.chdir(ROOT / "backend")
sys.path.insert(0, str(ROOT / "backend"))
cloud = os.environ.get("RENDER") == "true" or os.environ.get("INKWELL_CLOUD") == "1"
if cloud and (not os.environ.get("DATABASE_URL", "").startswith(("postgres://", "postgresql://", "postgresql+psycopg://")) or len(os.environ.get("JWT_SECRET", "")) < 32):
    raise RuntimeError("Cloud hosting requires a PostgreSQL DATABASE_URL and a strong JWT_SECRET.")
if not cloud and not Path(".env").exists():
    Path(".env").write_text("DATABASE_URL=sqlite:///./inkwell_v3.db\n"
                            f"JWT_SECRET={secrets.token_urlsafe(48)}\n"
                            "ANTHROPIC_API_KEY=\n")

from app.setup_db import setup

setup()

if sys.argv[1:] == ["admin"]:
    from scripts.create_admin import main
    main()
elif sys.argv[1:] in (["invite"], ["reset"]):
    from scripts.account_codes import main
    main("INVITE" if sys.argv[1] == "invite" else "RESET")
else:
    import uvicorn
    from app.web import site
    if cloud:
        from scripts.create_admin import bootstrap
        bootstrap()
    else:
        print("\nInkwell is running: open http://localhost:8000  (Ctrl+C to stop)\n")
    uvicorn.run(site, host="0.0.0.0" if cloud else "127.0.0.1", port=int(os.environ.get("PORT", "10000")) if cloud else 8000)
