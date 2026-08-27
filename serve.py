"""Convenience launcher: runs uvicorn with HOST/PORT from app/config.py.

Equivalent to `uv run uvicorn app.main:app --host <HOST> --port <PORT>`,
but reads the values from .env / environment so nothing has to be typed
per launch. Usage:

    uv run python serve.py
"""

import uvicorn

from app.config import HOST, PORT
from app.main import app

if __name__ == "__main__":
    uvicorn.run(app, host=HOST, port=PORT)
