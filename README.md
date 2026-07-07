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

## Author

Legacy Code Alchemist Team - Tushar Kumar