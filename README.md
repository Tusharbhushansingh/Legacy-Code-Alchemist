# Legacy Code Alchemist

AI-powered platform for analyzing legacy IBM i applications and generating modern documentation.

## Vision

Legacy Code Alchemist helps organizations understand and modernize legacy applications by:

- Importing source code from Git repositories
- Scanning source files
- Analyzing business logic using AI
- Generating technical documentation
- Creating modernization insights

## Current Technology Stack

### Backend
- FastAPI
- Python 3.10+
- SQLAlchemy
- PostgreSQL

### Frontend
- React (planned)

### AI
- OpenAI
- LangChain (planned)

### Infrastructure
- Docker
- Docker Compose

---

## Current Features

### Completed

- PostgreSQL integration
- SQLAlchemy configuration
- Project model
- Project schema
- Project API
- Project repository
- Database connectivity

### In Progress

- Git repository registration
- Source code scanning

### Planned

- AI code analysis
- Documentation generation
- Modernization recommendations

---

## Project Structure

backend/
app/
api/
models/
schemas/
repositories/
services/
main.py

frontend/

docs/

infrastructure/

---

## Run Backend

```bash
cd backend
uvicorn app.main:app --reload
```

Open:

http://localhost:8000/docs

---

## Database

PostgreSQL is used as the primary database.

Database tables currently:

- projects

---

## Docker

Copy the example environment files before starting the Docker stack:

```bash
cp .env.example .env
cp backend/.env.example backend/.env
```

The root `.env` file is used by Docker Compose. The backend `.env` file is for running FastAPI outside Docker with a local PostgreSQL connection.

Docker services:

- `db`: PostgreSQL 18, exposed on host port `5433` by default to avoid conflicts with local PostgreSQL on `5432`
- `migrate`: one-time Alembic migration service that runs `alembic upgrade head`
- `api`: FastAPI backend exposed on host port `8000` by default

Build and inspect the Docker configuration:

```bash
docker compose config
docker compose build
```

Start the stack:

```bash
docker compose up
```

Start in the background:

```bash
docker compose up -d
```

Inspect containers and logs:

```bash
docker compose ps
docker compose logs api
docker compose logs db
docker compose logs migrate
```

Stop containers without deleting PostgreSQL data:

```bash
docker compose down
```

Do not run `docker compose down -v` unless you intentionally want to delete the Docker PostgreSQL volume.

Open:

http://localhost:8000/docs

---

## Author

Legacy Code Alchemist Team - Tushar Kumar
