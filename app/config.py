import os

from dotenv import load_dotenv

# Central configuration for the whole application. Every deployment knob
# lives here: a .env file at the backend root is loaded automatically, and
# real environment variables always take precedence over .env values.

BACKEND_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

load_dotenv(os.path.join(BACKEND_ROOT, ".env"))

# Single service mode: directory with the built frontend (the `dist` folder
# produced by `pnpm build` in frontend-El-Switcher). Empty = API-only mode.
# Relative paths are resolved against the backend repo root, not the CWD.
FRONTEND_DIR = os.getenv("FRONTEND_DIR", "")
if FRONTEND_DIR and not os.path.isabs(FRONTEND_DIR):
    FRONTEND_DIR = os.path.join(BACKEND_ROOT, FRONTEND_DIR)
FRONTEND_DIR = os.path.abspath(FRONTEND_DIR) if FRONTEND_DIR else ""
HAS_FRONTEND = bool(FRONTEND_DIR) and os.path.isdir(FRONTEND_DIR)

# SQLAlchemy connection string. Defaults to a SQLite file at the backend
# root (created automatically on startup). Tests use their own test.db.
DATABASE_URL = os.getenv(
    "DATABASE_URL", f"sqlite:///{os.path.join(BACKEND_ROOT, 'switcher.db')}"
)

# Address and port the server binds to. 127.0.0.1 exposes the server only
# to the local machine; 0.0.0.0 exposes it to the whole network.
HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", "8000"))

# Origins allowed by CORS, comma separated. Same-origin traffic (single
# service mode, or the dev server proxying) never triggers CORS, so "*"
# is fine for local/LAN use. Restrict it when hosting the frontend on a
# different domain than the API.
_cors_origins = os.getenv("CORS_ORIGINS", "*").strip()
CORS_ORIGINS = (
    ["*"]
    if _cors_origins in ("", "*")
    else [
        origin.strip() for origin in _cors_origins.split(",") if origin.strip()
    ]
)
