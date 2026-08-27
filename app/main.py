import os
import socketio

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager

from app.db.db import Base, engine
from app.errors.handlers import (
    NotFoundError,
    ForbiddenError,
    value_error_handler,
    generic_exception_handler,
    not_found_error_handler,
    forbidden_error_handler,
)
from app.routers import (
    game,
    join,
    start,
    end_turn,
    leave,
    figures,
    move,
    validate_figure,
    cancel_move,
    chat,
)
from app.routers.sio_game import sio_game
from app.routers.sio_lobby import sio_lobby
from app.routers.sio_game_list import sio_game_list


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup event
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(lifespan=lifespan)

# Register error handlers
app.add_exception_handler(ValueError, value_error_handler)
app.add_exception_handler(Exception, generic_exception_handler)
app.add_exception_handler(NotFoundError, not_found_error_handler)
app.add_exception_handler(ForbiddenError, forbidden_error_handler)

# CORS configuration
# Configuración no implementada, ejemplo:
"""
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://dominio.com",  # Permite solo tu dominio principal
                                # Agregar subdominios correspondientes
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST"],  # Permite solo métodos necesarios
    allow_headers=["Content-Type", "Authorization"],  # Permite solo encabezados necesarios
    
    # En producción, especifica solo los encabezados que tu API necesita aceptar.
)
"""

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "*"
    ],  # Especifica qué dominios están permitidos para hacer solicitudes a tu servidor.
    allow_credentials=True,  # Permite el envío de credenciales (como cookies) en las solicitudes CORS.
    allow_methods=[
        "*"
    ],  # Especifica qué métodos HTTP están permitidos para solicitudes CORS ["GET", "POST", "PUT", "DELETE"]
    allow_headers=[
        "*"
    ],  # Especifica qué encabezados pueden ser enviados en solicitudes CORS. (Content-Type, Authorization, etc.)
)

# No es necesario cargar ni guardar ningún estado, ya que no hay persistencia

app.include_router(game.router)
app.include_router(join.router)
app.include_router(start.router)
app.include_router(end_turn.router)
app.include_router(leave.router)
app.include_router(move.router)
app.include_router(chat.router)


# Register the figures router
app.include_router(figures.router)
app.include_router(validate_figure.router)
app.include_router(cancel_move.router)


# Mount the Socket.IO app
socket_app = socketio.ASGIApp(
    sio_game, other_asgi_app=app, socketio_path="/game/ws"
)
app.mount("/game/ws", socket_app)

socket_app = socketio.ASGIApp(
    sio_lobby, other_asgi_app=app, socketio_path="/game/lobby/ws"
)
app.mount("/game/lobby/ws", socket_app)

socket_app = socketio.ASGIApp(
    sio_game_list, other_asgi_app=app, socketio_path="/game_list/ws"
)
app.mount("/game_list/ws", socket_app)


# Single service mode (opt-in): set FRONTEND_DIR to the built frontend
# directory (e.g. ../frontend-El-Switcher/dist) to serve the React app
# from this same uvicorn process. API routes and websocket mounts are
# registered above, so they keep precedence over the SPA fallback.
_frontend_dir = os.getenv("FRONTEND_DIR", "")
FRONTEND_DIR = os.path.abspath(_frontend_dir) if _frontend_dir else ""
HAS_FRONTEND = bool(FRONTEND_DIR) and os.path.isdir(FRONTEND_DIR)


@app.get("/")
def read_root():
    if HAS_FRONTEND:
        return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))
    return {"message": "Welcome to The Switcher API"}


if HAS_FRONTEND:

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        candidate = os.path.normpath(os.path.join(FRONTEND_DIR, full_path))
        if (
            full_path
            and candidate.startswith(FRONTEND_DIR + os.sep)
            and os.path.isfile(candidate)
        ):
            return FileResponse(candidate)
        return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))
