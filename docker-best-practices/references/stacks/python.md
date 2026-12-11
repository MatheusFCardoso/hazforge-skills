# Python containers

Identify Python version, package manager, dependency/lock format, native extensions, application module, and server command. A requirements file with unconstrained ranges is not a lockfile. Preserve uv, Poetry, pip-tools, or other existing workflows rather than replacing them.

Prefer a compatible maintained Python Slim candidate when glibc/native wheels matter. Alpine may require compiling extensions when a musl wheel is unavailable; compare actual dependencies and build cost.

## Wheels and virtual environments

Build native wheels in a builder with the required headers/toolchain; retain only runtime shared libraries in the final image. Wheels must match Python ABI, architecture, and libc. A virtual environment copied across stages still depends on a compatible interpreter at the same path and runtime libraries.

Example fragment; prerequisites: a pip-based project with a fully pinned `requirements.lock`, a compatible base with pip/venv, and build requirements already accounted for:

```dockerfile
COPY requirements.lock ./
RUN --mount=type=cache,target=/root/.cache/pip \
    python -m pip wheel --wheel-dir=/wheels -r requirements.lock
RUN python -m venv /opt/venv \
    && /opt/venv/bin/python -m pip install --no-index \
       --find-links=/wheels -r requirements.lock
```

Copy `/opt/venv` into the ABI-compatible runtime, not `/wheels` and the compiler toolchain. This fragment illustrates staging, not a complete lock/integrity policy: use hash verification when the lock format and built-wheel workflow support it. Pin build-system dependencies as well when reproducibility requires it. Do not suppress package integrity checks to make a build pass.

Use a dependency cache mount only for downloads; exclude local `.venv` from the context. Keep runtime files accessible to the non-root user and provide only required writable directories. Configure unbuffered stdout if the application's logging requires it.

## Production serving

- FastAPI uses ASGI: preserve the configured production ASGI server, application import string, worker model, and lifecycle behavior.
- Flask commonly uses WSGI: retain its production WSGI server and verified import/factory target rather than the development server.
- Django needs the project's WSGI or ASGI deployment choice, static/media strategy, and migration procedure. Do not run migrations automatically in each replica unless the existing deployment explicitly coordinates that behavior.

Do not invent Gunicorn/Uvicorn dependencies, worker counts, import strings, ports, or health paths. Size workers and process counts from real CPU/memory and workload requirements. Do not edit application code just to add a probe or observability integration without authorization.

Sources: [Python image](https://hub.docker.com/_/python), [venv](https://docs.python.org/3/library/venv.html), [pip wheels](https://pip.pypa.io/en/stable/cli/pip_wheel/), [repeatable installs](https://pip.pypa.io/en/stable/topics/repeatable-installs/), [uv Docker](https://docs.astral.sh/uv/guides/integration/docker/), [FastAPI containers](https://fastapi.tiangolo.com/deployment/docker/), [Flask deployment](https://flask.palletsprojects.com/en/stable/deploying/), [Django deployment](https://docs.djangoproject.com/en/stable/howto/deployment/).
