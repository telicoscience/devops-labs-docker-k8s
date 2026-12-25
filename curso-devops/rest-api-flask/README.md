# Lab 02 · Flask API with MongoDB

[All labs](../../README.md) · [Tests](tests/test_application.py) · [Compose](docker-compose.yml) · [Course reference](../projeto_full/)

The API creates and retrieves synthetic user records. A successful request to `/` shows that Flask can answer HTTP requests. A request to `/users` also checks the path from the application to MongoDB.

```mermaid
flowchart LR
    Client[curl] -->|localhost port 5000| API[Flask API]
    API -->|service name mongodb| DB[(MongoDB)]
    DB --> Volume[(mongo-data)]
    Tests[pytest] --> Factory[Flask test client]
    Factory --> Mock[(mongomock)]
```

## Run tests without Docker

Follow the [Python 3.12 setup](../../README.md#run-the-api-tests) from the repository root. With that virtual environment active, use the following commands from the root.

```bash
make test
python -m pytest -q curso-devops/rest-api-flask/tests/test_application.py::test_create_and_read_user
```

The [development dependencies](requirements-dev.txt) include the [runtime dependencies](requirements.txt), pytest, mongomock and Flake8. The tests create their own data and disconnect the mock client after each case. The pinned Werkzeug version emits deprecation warnings on Python 3.12. These tests do not exercise networking or database authentication.

## Run with Docker Compose

Use Docker Compose v2, Make, curl and OpenSSL on a local development machine. All commands below start at the repository root. Port 5000 must be free.

Create a local password once. Keep the same file while the database volume exists. If you already have an environment file, check that it defines `MONGODB_PASSWORD`. An exported shell variable takes precedence.

```bash
api=curso-devops/rest-api-flask
if [ ! -e "$api/.env" ]; then
  (umask 077 && openssl rand -hex 24 | sed 's/^/MONGODB_PASSWORD=/' > "$api/.env")
fi
docker compose -f "$api/docker-compose.yml" config --quiet
make compose
docker compose -f "$api/docker-compose.yml" ps
curl -fsS --retry 5 --retry-connrefused http://127.0.0.1:5000/
curl -fsS --retry 5 --retry-connrefused http://127.0.0.1:5000/users
```

Expect a JSON greeting and, on a fresh database, an empty list. Compose starts MongoDB first but does not wait for it to accept connections. If the second request fails, inspect the logs and check the password used when the database was initialized.

```bash
docker compose -f curso-devops/rest-api-flask/docker-compose.yml logs --tail 30 api mongodb
make down
```

The named volume survives `make down`. Editing the password in the file does not rotate the password stored by MongoDB. The API container runs as a non-root user. The database connection still uses the initial MongoDB administrator. The development stack binds the API to loopback, mounts the application source and keeps MongoDB off host ports.

## HTTP contract

| Method and route | Expected behavior |
| --- | --- |
| `GET /` | 200 with a JSON greeting. |
| `GET /users` | 200 with an array of records. |
| `POST /user` | 200 with a creation message. Invalid or duplicate CPF returns 400. |
| `GET /user/<cpf>` | 200 with a one-element array, or 400 if the user is missing. |
| `GET /user` or `POST /user/<cpf>` | 405 because the method is unsupported. |

Send JSON with `first_name`, `last_name`, `email`, `birth_date` (YYYY-MM-DD) and `cpf` (formatted with periods and a hyphen). The [test fixture](tests/test_application.py) provides a synthetic example. See the [routes](application/__init__.py), [handlers](application/app.py) and [model](application/model.py).

## Scope and limitations

The API has no access control. Identifiers appear in paths, logs and responses. Keep it local and never use real personal data. The [security task](https://github.com/telicoscience/devops-labs-docker-k8s/issues/3) tracks replacement of CPF lookups and access restrictions.

Compose selects `DevConfig` with `FLASK_ENV=development`. The [entry point](wsgi.py) otherwise selects the legacy hosted MongoDB configuration. The [Vercel workflow](examples/vercel-workflow.yml) and [deployment targets](examples/deployment-targets.mk) are archived course examples outside the active build. Neither runs during `make test` or `make compose`.
