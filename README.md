# LuckyDraw Flask

A simple restaurant draw application using Flask, SQLAlchemy, and MariaDB.

## Requirements

- Docker Engine with Docker Compose v2, or Python 3.13
- MariaDB 11.4 for Docker Compose
- Python dependencies from `requirements.txt` (runtime) and `requirements-dev.txt` (tests)

## Docker Compose

1. Create `.env` from `.env.example` and replace the placeholder with a strong local database password.
2. Create `instance/local.cfg` with the same password:

```python
SQLALCHEMY_DATABASE_URI = "mysql+pymysql://root:YOUR_PASSWORD@mariadb:3306/luckydraw?charset=utf8mb4"
SQLALCHEMY_TRACK_MODIFICATIONS = False
```

Use URL encoding for special characters in the database password.

3. Start the application and initialize the existing Alembic schema:

```sh
docker compose up -d --build
docker compose exec web flask db upgrade
```

4. Open http://localhost:5000 .

**Existing data:** Back up MariaDB before updating. The previous setup used an unpinned image, allowed an empty root password, and did not configure a persistent named volume. Do not delete existing containers/volumes before extracting a backup. The new Compose file creates a fresh named volume and will not automatically import your old database.

The Docker service publishes port 5000 on localhost only. Do not expose the development server to the public Internet.

## Local development / tests

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
pytest -q
```

For a local database, create `instance/local.cfg` and run `flask db upgrade`. The tests use an in-memory SQLite database and never touch the MariaDB service.

## Dependency maintenance

`requirements.txt` is the runtime dependency source. The previous Pipenv lockfile was generated for Python 3.6 and is intentionally removed. If you prefer Pipenv, regenerate its lockfile using Python 3.13 before relying on `pipenv sync`.

The version ranges permit patch-level updates within supported dependency families. Review and run tests before taking future major upgrades.
