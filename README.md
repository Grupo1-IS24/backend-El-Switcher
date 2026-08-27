# El Switcher (backend).

## Descripción

Este repositorio corresponde al backend del juego "El Switcher", desarrollado para la materia Ingeniería del Software dictada el año 2024 en FAMAF.

## Tabla de Contenidos

0. [Quick Start](#quick-start)
1. [Requisitos previos](#requisitos-previos)
2. [Ejecutar el código del proyecto](#ejecutar-el-código-del-proyecto)
3. [Base de datos](#base-de-datos)
4. [Actualizar requirements.txt](#actualizar-requirementstxt)
5. [Dependencias necesarias para el proyecto](#dependencias-necesarias-para-el-proyecto)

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

1. `Instalar las dependencias necesarias`: Para instalar los las dependencias que necesita nuestro proyecto, haremos lo siguiente:

    ```bash
    uv pip install -r requirements.txt
    ```

    Esto instalará todos las dependencias definidas en el archivo `requirements.txt`, los cuáles serán precisamente las dependencias que usaremos en nuestro proyecto.


2. `Correr el proyecto`: Para correr el proyecto vamos a tener que utilizar `uvicorn`. Estando en la raíz del repositorio, ejecutamos:

    ```bash
    uv run uvicorn app.main:app --reload
    ```

    Esto nos dará mucha información, pero nos interesará aquella que se parezca a lo siguiente:

    ```bash
    INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
    ```

    Esto nos está indicando que nuestro servidor está corriendo de manera local en `http://127.0.0.1:8000`.

## Base de datos

El proyecto usa `SQLite` por defecto.

- Al iniciar el servidor se crea automáticamente el archivo `switcher.db` en la raíz del repositorio, junto con todas las tablas necesarias.
- Las pruebas (`pytest`) usan un archivo **distinto**, `test.db`, también en la raíz del repositorio, de manera que correr los tests nunca afecta a la base de datos del servidor.
- El archivo de la base de datos puede eliminarse con seguridad para resetear el estado del juego.
- Si se quiere usar otro motor (por ejemplo MySQL), se puede definir la variable de entorno `DATABASE_URL` con la cadena de conexión correspondiente, como por ejemplo:

    ```bash
    export DATABASE_URL="mysql+pymysql://usuario:contraseña@localhost:3306/switcher"
    ```


## Dependencias necesarias para el proyecto

En el archivo `requirements.txt` se encuentran todos las dependencias necesarias que tendrá nuestro proyecto. Si se agrega una nueva dependencia al proyecto, debemos actualizar dicho archivo usando el siguiente comando: 

```bash
uv pip freeze > requirements.txt
```

Algunas de las dependencias más importantes y cuál es su funcionalidad en el proyecto:

* `FastAPI`: Es el framework que utilizaremos para crear los endpoints de nuestra API.

* `Uvicorn`: Es un servidor que utilizamos para ejecutar las aplicaciones creadas con FastAPI.

* `Pydantic`: Es una biblioteca que FastAPI utiliza para la validación y serialización de datos. Se descarga automáticamente junto con `FastAPI`.

* `SQLAlchemy`: Es el ORM que utilizamos para definir los modelos y comunicarnos con la base de datos.