# El Switcher (backend).

[Versión en español](README.md)

## Description

This repository holds the backend of "El Switcher", a game developed for the Software Engineering course taught in 2024 at FAMAF.

## Table of Contents

0. [Quick Start](#quick-start)
1. [Prerequisites](#prerequisites)
2. [Running the project](#running-the-project)
3. [Configuration](#configuration)
4. [Single service mode](#single-service-mode)
5. [Database](#database)
6. [Deployment](#deployment)
7. [Updating requirements.txt](#updating-requirementstxt)
8. [Main dependencies](#main-dependencies)

## Quick Start
Happy path from a clean clone to a running project.

0. ### Install uv
    ```bash
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

1. ### Create the venv
    ```bash
    uv venv --python 3.12
    ```

2. ### Install dependencies
    ```bash
    uv pip install -r requirements.txt
    ```

3. ### Run the project
    With `uv run` there is no need to activate the venv. Start the server:
    ```bash
    uv run uvicorn app.main:app --reload
    ```
    The SQLite database (`switcher.db`) is created automatically on startup.

    `--reload` restarts the server on every code change: handy in development, but do not use it to play or deploy.

    This way the server starts in *API mode* (endpoints only; `GET /` returns a JSON). Optional: set `FRONTEND_DIR` in the `.env` (`cp .env.example .env`) and the same process will also serve the compiled frontend; in that case, start it with `uv run python serve.py`. Details in [Single service mode](#single-service-mode).

4. ### Run the tests:
    ```bash
    uv run pytest
    ```
    Tests use the `test.db` database, separate from the server's (`switcher.db`).

    Leftover test files can be cleaned up with:
    ```bash
    uv run python cleanup.py
    ```

## Prerequisites

Python `3.12` is recommended for this project.

As is good practice in Python, work inside a virtual environment, which makes dependency management easier.

[`uv`](https://docs.astral.sh/uv/) lets you manage Python versions and virtual environments simply:

### Creating the virtual environment.

1. `Install uv`: if you do not have it yet:

    ```bash
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

2. `Create the environment`: from the repository root:

    ```bash
    uv venv --python 3.12
    ```

    This creates a `.venv` directory holding your virtual environment.

### Using the virtual environment.

With `uv` there is no need to activate the environment manually: prefixing any command with `uv run` executes it inside the environment (e.g. `uv run pytest` or `uv run uvicorn app.main:app --reload`).

If you prefer activating it manually:

- `macOS / Linux:`

  ```bash
  source .venv/bin/activate
  ```

- `Windows (powershell):`
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```

You will know it worked when a `(.venv)` prefix appears in your console prompt.


## Running the project

1. `Install the dependencies`:

    ```bash
    uv pip install -r requirements.txt
    ```

    This installs everything declared in `requirements.txt`.

2. `Start the server` with `uvicorn`, from the repository root:

    ```bash
    uv run uvicorn app.main:app --reload
    ```

    Look for a line like:

    ```bash
    INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
    ```

    This means the server is running locally at `http://127.0.0.1:8000`.

## Configuration

All server configuration is centralized in `app/config.py` and is controlled **without touching code**: through environment variables or a `.env` file at the repository root, which is loaded automatically on startup.

Start by copying the included example and uncommenting/adjusting what you need:

```bash
cp .env.example .env
```

The `.env` file is git-ignored (it holds machine-specific configuration). Reading priority: **environment variable > `.env` > default value**.

| Variable | Default | Description |
| --- | --- | --- |
| `FRONTEND_DIR` | *(empty)* | Path to the built frontend's `dist` folder (see [Single service mode](#single-service-mode)). If unset, the backend runs in API-only mode. |
| `DATABASE_URL` | `sqlite:///switcher.db` | SQLAlchemy connection string. Defaults to a SQLite file at the backend root (created automatically). |
| `HOST` | `127.0.0.1` | Address the server listens on. `0.0.0.0` exposes it to the whole network. |
| `PORT` | `8000` | HTTP port. |
| `CORS_ORIGINS` | `*` | CORS-allowed origins, comma separated (e.g. `https://my-game.com,https://other.com`). Single service mode is *same-origin* and never triggers CORS; restricting this is only needed if the frontend is served from a different domain. |

To start the server straight from the configuration values (no flags needed):

```bash
uv run python serve.py
```

`serve.py` reads `HOST` and `PORT` from the configuration and starts `uvicorn` with them. It is equivalent to:

```bash
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

## Single service mode

The backend can also serve the compiled frontend, so that **a single process** provides the whole application (React + API + WebSockets, all on the same origin). This is the recommended way to play and to deploy.

1. `Build the frontend`: in the frontend repository:

    ```bash
    pnpm install
    pnpm build
    ```

    This generates the `frontend-El-Switcher/dist` directory.

2. `Set FRONTEND_DIR`: in the backend's `.env` (create it from `.env.example` if it does not exist yet):

    ```bash
    echo "FRONTEND_DIR=../frontend-El-Switcher/dist" >> .env
    ```

3. `Start the server`:

    ```bash
    uv run python serve.py
    ```

    Everything is now available at `http://localhost:8000` (SPA, API and WebSockets, all same-origin).

You can also set the variable inline, without a `.env`:

```bash
FRONTEND_DIR=../frontend-El-Switcher/dist uv run uvicorn app.main:app
```

- If `FRONTEND_DIR` is **not** set, the backend runs in *API mode*: `GET /` returns a welcome JSON and the frontend must be served separately (e.g. with `pnpm dev` and `VITE_API_URL=http://localhost:8000`, see the frontend README).

## Database

The project uses `SQLite` by default: there is no database engine to install or administer.

- On startup the server automatically creates `switcher.db` at the repository root, along with every required table.
- Tests (`pytest`) use a **different** file, `test.db`, also at the repository root, so running tests never affects the server's database.
- The database file can be safely deleted to reset the game state.
- To use another engine (e.g. MySQL), set `DATABASE_URL` in the `.env` (or as an environment variable) with the matching connection string, e.g.:

    ```bash
    DATABASE_URL="mysql+pymysql://user:password@localhost:3306/switcher"
    ```

## Deployment

This section describes how to make the server accessible in different scenarios, from simplest to most involved. In every case the server is **a single process** (uvicorn) serving the SPA, the API and the WebSockets.

### 1. This machine only (localhost)

The default behavior: `uv run python serve.py` listens on `127.0.0.1:8000`, reachable only from the same machine at `http://localhost:8000`.

### 2. Local network (LAN)

For other machines on the same network (e.g. friends on your Wi-Fi) to play:

1. Expose the server to the network. In the `.env`:

    ```bash
    HOST=0.0.0.0
    ```

    or inline:

    ```bash
    uv run uvicorn app.main:app --host 0.0.0.0 --port 8000
    ```

2. Open the port in the firewall if needed (example with `ufw`):

    ```bash
    sudo ufw allow 8000/tcp
    ```

3. Players visit `http://<your-machine-IP>:8000` (find the IP with `ip addr` or `hostname -I`).

### 3. VPS with a domain (Internet)

Concrete recipe for your own VPS (Debian/Ubuntu) with a domain, HTTPS and auto-start on boot. Assuming the repositories were placed in `/opt/elswitcher/`:

```text
/opt/elswitcher/
    ├─ backend-El-Switcher/
    └─ frontend-El-Switcher/
```

a. `Build the frontend` on the server (or build locally and upload the `dist` folder):

    ```bash
    cd /opt/elswitcher/frontend-El-Switcher
    pnpm install && pnpm build
    ```

b. `Configure the backend`: create `.env` next to `serve.py`. When nginx is in front, uvicorn should listen **on localhost only**; nginx handles public access:

    ```bash
    cd /opt/elswitcher/backend-El-Switcher
    cp .env.example .env
    # in .env:
    #   FRONTEND_DIR=/opt/elswitcher/frontend-El-Switcher/dist
    #   HOST=127.0.0.1
    #   PORT=8000
    ```

c. `Install nginx and certbot`:

    ```bash
    sudo apt update
    sudo apt install -y nginx certbot python3-certbot-nginx
    ```

d. `Create the systemd service` at `/etc/systemd/system/elswitcher.service` so the process starts on boot and restarts if it crashes:

    ```ini
    [Unit]
    Description=El Switcher (FastAPI + Socket.IO)
    After=network.target

    [Service]
    Type=simple
    User=your_user
    WorkingDirectory=/opt/elswitcher/backend-El-Switcher
    EnvironmentFile=/opt/elswitcher/backend-El-Switcher/.env
    ExecStart=/opt/elswitcher/backend-El-Switcher/.venv/bin/python serve.py
    Restart=always
    RestartSec=3

    [Install]
    WantedBy=multi-user.target
    ```

    Notes: `EnvironmentFile` loads the `.env`, so all configuration still comes from that single file. `Environment=FRONTEND_DIR=...` inside the unit works too. Adjust `User` to the owner of the files.

e. `Configure nginx` at `/etc/nginx/sites-available/elswitcher`. The `map` block must live outside the `server` block (e.g. in `/etc/nginx/conf.d/websocket.conf` or at the top of this same file): it tells nginx when to upgrade to WebSocket, required by the three Socket.IO endpoints (`/game/ws`, `/game/lobby/ws` and `/game_list/ws`):

    ```nginx
    map $http_upgrade $connection_upgrade {
        default upgrade;
        ''      close;
    }

    server {
        listen 80;
        server_name your-domain.com;   # or the VPS public IP

        location / {
            proxy_pass http://127.0.0.1:8000;
            proxy_http_version 1.1;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;

            # WebSocket upgrade (Socket.IO).
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection $connection_upgrade;
            proxy_read_timeout 86400s;
        }
    }
    ```

    Enable it:

    ```bash
    sudo ln -s /etc/nginx/sites-available/elswitcher /etc/nginx/sites-enabled/
    sudo nginx -t && sudo systemctl reload nginx
    ```

f. `HTTPS with Let's Encrypt` (one command; certbot edits the nginx config for you):

    ```bash
    sudo certbot --nginx -d your-domain.com
    ```

g. `Start everything`:

    ```bash
    sudo systemctl daemon-reload
    sudo systemctl enable --now elswitcher
    ```

    The game is now available at `https://your-domain.com`. To update it: `git pull`, `pnpm build` if the frontend changed, then `sudo systemctl restart elswitcher`.

## Updating requirements.txt

`requirements.txt` holds every dependency the project needs. After adding a dependency, update the file with:

```bash
uv pip freeze > requirements.txt
```

The most important ones and their role in the project:

* `FastAPI`: the framework used to build the API endpoints.

* `Uvicorn`: the ASGI server that runs the FastAPI application.

* `Pydantic`: the library FastAPI uses for validation and serialization. Installed automatically with FastAPI.

* `SQLAlchemy`: the ORM used to define models and talk to the database.

* `python-dotenv`: loads configuration variables from a `.env` file (see [Configuration](#configuration)).

* `python-socketio`: implements the WebSockets (lobby, game and game list) that carry the game's real-time communication.
