"""Start Inkwell:  python run.py      Create an admin:  python run.py admin"""
import os
import secrets
import sys
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
os.chdir(ROOT / "backend")
sys.path.insert(0, str(ROOT / "backend"))
if not Path(".env").exists():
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
    print("\nInkwell is running: open http://localhost:8000  (Ctrl+C to stop)\n")
    uvicorn.run(site, host="127.0.0.1", port=8000)
