# El Switcher (backend).

[English version](README.en.md)

## Descripción

Este repositorio corresponde al backend del juego "El Switcher", desarrollado para la materia Ingeniería del Software dictada el año 2024 en FAMAF.

## Tabla de Contenidos

0. [Quick Start](#quick-start)
1. [Requisitos previos](#requisitos-previos)
2. [Ejecutar el código del proyecto](#ejecutar-el-código-del-proyecto)
3. [Configuración](#configuración)
4. [Modo servicio único](#modo-servicio-único)
5. [Base de datos](#base-de-datos)
6. [Deploy/Implementación](#deployimplementación)
7. [Actualizar requirements.txt](#actualizar-requirementstxt)
8. [Dependencias necesarias para el proyecto](#dependencias-necesarias-para-el-proyecto)

## Quick Start
Happy path desde un clone limpio hasta ejecutar el proyecto.

0. ### Instalar uv
    ```bash
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

1. ### Crear venv
    ```bash
    uv venv --python 3.12
    ```

2. ### Instalar dependencias
    ```bash
    uv pip install -r requirements.txt
    ```

3. ### Correr el proyecto
    Con `uv run` no hace falta activar el venv. Iniciamos el programa:
    ```bash
    uv run uvicorn app.main:app --reload
    ```
    La base de datos SQLite (`switcher.db`) se creará automáticamente al iniciar.

    `--reload` reinicia el servidor ante cada cambio de código: es útil en desarrollo, pero no debe usarse para jugar o deployear.

    Así el servidor arranca en *modo API* (solo endpoints; `GET /` devuelve un JSON). Opcional: definí `FRONTEND_DIR` en el `.env` (`cp .env.example .env`) y el mismo proceso servirá también el frontend compilado; en ese caso, levantalo con `uv run python serve.py`. Detalles en [Modo servicio único](#modo-servicio-único).

4. ### Correr tests:
    Se pueden correr los tests definidos con
    ```bash
    uv run pytest
    ```
    Los tests usan la base de datos `test.db`, separada de la del servidor (`switcher.db`).

    Se pueden limpiar los archivos residuales de tests con el script
    ```bash
    uv run python cleanup.py
    ```

## Requisitos previos.

Para poder correr este proyecto es recomendable tener la versión `3.12` de `Python`.

Además, en Python es una buena práctica trabajar dentro de un entorno virtual, ya que nos facilitará la gestión de las dependencias.

[`uv`](https://docs.astral.sh/uv/) nos permite manejar versiones y entornos virtuales de Python de forma simple:

### Crear entorno virtual.

1. `Instalar uv`: Si no lo tenemos instalado, podemos instalarlo con:

    ```bash
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

2. `Crear el entorno virtual`: Estando en la raíz del repositorio, ejecutamos:

    ```bash
    uv venv --python 3.12
    ```

    Dicho comando nos creará un directorio llamado `.venv`, el cuál contendrá la información de nuestro entorno virtual.

### Ejecutar entorno virtual.

Con `uv` no hace falta activar el entorno virtual manualmente: anteponiendo `uv run` a cualquier comando, este se ejecutará dentro del entorno virtual (por ejemplo, `uv run pytest` o `uv run uvicorn app.main:app --reload`).

Si preferimos activarlo manualmente:

- `Para macOS y Linux:`

  ```bash
  source .venv/bin/activate
  ```

- `Para Windows (powershell):`
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```

Y notaremos que el comando ha funcionado si ahora nos aparece un `(.venv)` al inicio del prompt en la consola.


## Ejecutar el código

A continuación se darán una serie de pasos necesarios para poder ejecutar el código del proyecto:

1. `Instalar las dependencias necesarias`: 

    ```bash
    uv pip install -r requirements.txt
    ```

    Esto instalará todas las dependencias definidas en el archivo `requirements.txt`.


2. `Correr el proyecto`: Para esto vamos a utilizar `uvicorn`. Estando en la raíz del repositorio, ejecutamos:

    ```bash
    uv run uvicorn app.main:app --reload
    ```

    Esto nos dará mucha información, pero nos interesará aquella que se parezca a lo siguiente:

    ```bash
    INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
    ```

    Esto nos está indicando que nuestro servidor está corriendo de manera local en `http://127.0.0.1:8000`.

## Configuración

Toda la configuración del servidor está centralizada en `app/config.py` y se controla **sin tocar código**: por variables de entorno o mediante un archivo `.env` en la raíz del repositorio, que se carga automáticamente al iniciar.

Para empezar, copiá el ejemplo incluido y descomentá/ajustá lo que necesites:

```bash
cp .env.example .env
```

El archivo `.env` está ignorado por git (contiene configuración propia de cada máquina). Prioridad de lectura: **variable de entorno > `.env` > valor por defecto**.

| Variable | Por defecto | Descripción |
| --- | --- | --- |
| `FRONTEND_DIR` | *(vacío)* | Ruta al `dist` del frontend compilado (ver [Modo servicio único](#modo-servicio-único)). Si no se define, el backend corre en modo API. |
| `DATABASE_URL` | `sqlite:///switcher.db` | Cadena de conexión SQLAlchemy. Por defecto, SQLite en la raíz del backend (se crea sola). |
| `HOST` | `127.0.0.1` | Dirección en la que escucha el servidor. `0.0.0.0` lo expone a toda la red. |
| `PORT` | `8000` | Puerto HTTP del servidor. |
| `CORS_ORIGINS` | `*` | Orígenes permitidos por CORS, separados por coma (ej.: `https://mi-juego.com,https://otro.com`). El modo servicio único es *same-origin* y no dispara CORS; solo hace falta restringirlo si el frontend se sirve desde otro dominio. |

Para levantar el servidor usando directamente los valores de la configuración (sin pasar flags cada vez):

```bash
uv run python serve.py
```

`serve.py` lee `HOST` y `PORT` de la configuración y levanta `uvicorn` con ellos. Es equivalente a:

```bash
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

## Modo servicio único

El backend puede servir también el frontend compilado, de manera que **un solo proceso** ofrece la aplicación completa (React + API + WebSockets, todos en el mismo origen). Es la forma recomendada de jugar y deployear.

1. `Compilar el frontend`: En el repositorio del frontend, ejecutamos:

    ```bash
    pnpm install
    pnpm build
    ```

    Esto genera el directorio `frontend-El-Switcher/dist`.

2. `Configurar FRONTEND_DIR`: En el `.env` del backend (crealo desde `.env.example` si todavía no existe):

    ```bash
    echo "FRONTEND_DIR=../frontend-El-Switcher/dist" >> .env
    ```

3. `Correr el servidor`:

    ```bash
    uv run python serve.py
    ```

    Ahora todo está disponible en `http://localhost:8000` (la SPA, la API y los WebSockets, todos en el mismo origen).

También se puede definir la variable al ejecutar, sin `.env`:

```bash
FRONTEND_DIR=../frontend-El-Switcher/dist uv run uvicorn app.main:app
```

- Si `FRONTEND_DIR` **no** se define, el backend corre en *modo API*: `GET /` devuelve un JSON de bienvenida y el frontend debe servirse por separado (por ejemplo con `pnpm dev` y `VITE_API_URL=http://localhost:8000`, ver el README del frontend).

## Base de datos

El proyecto usa `SQLite` por defecto: no hace falta instalar ni administrar ningún motor de base de datos.

- Al iniciar el servidor se crea automáticamente el archivo `switcher.db` en la raíz del repositorio, junto con todas las tablas necesarias.
- Las pruebas (`pytest`) usan un archivo **distinto**, `test.db`, también en la raíz del repositorio, de manera que correr los tests nunca afecta a la base de datos del servidor.
- El archivo de la base de datos puede eliminarse con seguridad para resetear el estado del juego.
- Si se quiere usar otro motor (por ejemplo MySQL), se define `DATABASE_URL` en el `.env` (o como variable de entorno) con la cadena de conexión correspondiente, como por ejemplo:

    ```bash
    DATABASE_URL="mysql+pymysql://usuario:contraseña@localhost:3306/switcher"
    ```

## Deploy/Implementación

Esta sección describe cómo hacer el servidor accesible en distintos escenarios, de menor a mayor complejidad. En todos los casos el servidor es **un solo proceso** (uvicorn) que sirve la SPA, la API y los WebSockets.

### 1. Solo esta máquina (localhost)

El comportamiento por defecto: `uv run python serve.py` escucha en `127.0.0.1:8000`, accesible únicamente desde la misma máquina en `http://localhost:8000`.

### 2. Red local (LAN)

Para que otras máquinas de la misma red (por ejemplo, amigos en tu Wi-Fi) puedan jugar:

1. Exponé el servidor a la red. En el `.env`:

    ```bash
    HOST=0.0.0.0
    ```

    o al ejecutar:

    ```bash
    uv run uvicorn app.main:app --host 0.0.0.0 --port 8000
    ```

2. Abrí el puerto en el firewall si hace falta (ejemplo con `ufw`):

    ```bash
    sudo ufw allow 8000/tcp
    ```

3. Los jugadores entran a `http://<IP-de-tu-máquina>:8000` (la IP se puede obtener con `ip addr` o `hostname -I`).

### 3. VPS con dominio (Internet)

Receta concreta para un VPS propio (Debian/Ubuntu) con dominio, HTTPS y autoarranque. Suponiendo que los repositorios quedaron en `/opt/elswitcher/`:

```text
/opt/elswitcher/
    ├─ backend-El-Switcher/
    └─ frontend-El-Switcher/
```

a. `Construir el frontend` en el servidor (o compilar en tu máquina y subir el `dist`):

    ```bash
    cd /opt/elswitcher/frontend-El-Switcher
    pnpm install && pnpm build
    ```

b. `Configurar el backend`: crear `.env` junto a `serve.py`. De cara a nginx, lo correcto es que uvicorn escuche **solo en localhost**; el acceso público lo maneja nginx:

    ```bash
    cd /opt/elswitcher/backend-El-Switcher
    cp .env.example .env
    # en .env:
    #   FRONTEND_DIR=/opt/elswitcher/frontend-El-Switcher/dist
    #   HOST=127.0.0.1
    #   PORT=8000
    ```

c. `Instalar nginx y certbot`:

    ```bash
    sudo apt update
    sudo apt install -y nginx certbot python3-certbot-nginx
    ```

d. `Crear el servicio systemd` en `/etc/systemd/system/elswitcher.service` para que el proceso arranque solo y se reinicie si se cae:

    ```ini
    [Unit]
    Description=El Switcher (FastAPI + Socket.IO)
    After=network.target

    [Service]
    Type=simple
    User=tu_usuario
    WorkingDirectory=/opt/elswitcher/backend-El-Switcher
    EnvironmentFile=/opt/elswitcher/backend-El-Switcher/.env
    ExecStart=/opt/elswitcher/backend-El-Switcher/.venv/bin/python serve.py
    Restart=always
    RestartSec=3

    [Install]
    WantedBy=multi-user.target
    ```

    Notas: `EnvironmentFile` carga el `.env`, así que toda la configuración sigue viniendo de un único archivo. `Environment=FRONTEND_DIR=...` dentro del unit también sirve. Ajustá `User` al usuario dueño de los archivos.

e. `Configurar nginx` en `/etc/nginx/sites-available/elswitcher`. El bloque `map` debe ir fuera del `server` (por ejemplo, en `/etc/nginx/conf.d/websocket.conf` o al inicio de este mismo archivo): le indica a nginx cuándo hacer el *upgrade* a WebSocket, necesario para los tres endpoints de Socket.IO (`/game/ws`, `/game/lobby/ws` y `/game_list/ws`):

    ```nginx
    map $http_upgrade $connection_upgrade {
        default upgrade;
        ''      close;
    }

    server {
        listen 80;
        server_name tu-dominio.com;   # o la IP pública del VPS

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

    Lo habilitamos:

    ```bash
    sudo ln -s /etc/nginx/sites-available/elswitcher /etc/nginx/sites-enabled/
    sudo nginx -t && sudo systemctl reload nginx
    ```

f. `HTTPS con Let's Encrypt` (un solo comando, certbot edita la config de nginx por nosotros):

    ```bash
    sudo certbot --nginx -d tu-dominio.com
    ```

g. `Arrancar todo`:

    ```bash
    sudo systemctl daemon-reload
    sudo systemctl enable --now elswitcher
    ```

    El juego queda disponible en `https://tu-dominio.com`. Para actualizar el código: `git pull`, `pnpm build` si cambió el frontend, y `sudo systemctl restart elswitcher`.

## Actualizar requirements.txt

En el archivo `requirements.txt` se encuentran todas las dependencias necesarias que tendrá nuestro proyecto. Si se agrega una nueva dependencia al proyecto, debemos actualizar dicho archivo usando el siguiente comando: 

```bash
uv pip freeze > requirements.txt
```

Algunas de las dependencias más importantes y cuál es su funcionalidad en el proyecto:

* `FastAPI`: Es el framework que utilizaremos para crear los endpoints de nuestra API.

* `Uvicorn`: Es un servidor que utilizamos para ejecutar las aplicaciones creadas con FastAPI.

* `Pydantic`: Es una biblioteca que FastAPI utiliza para la validación y serialización de datos. Se descarga automáticamente junto con `FastAPI`.

* `SQLAlchemy`: Es el ORM que utilizamos para definir los modelos y comunicarnos con la base de datos.

* `python-dotenv`: Permite cargar variables de configuración desde un archivo `.env` (ver [Configuración](#configuración)).

* `python-socketio`: Implementa los WebSockets (lobby, partida y lista de partidas) sobre los que corre la comunicación en tiempo real del juego.
