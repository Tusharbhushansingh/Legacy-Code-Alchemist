# Legacy Code Alchemist Architecture

## High Level Flow

User
 ↓
Create Project
 ↓
Register Git Repository
 ↓
Clone Repository
 ↓
Scan Source Files
 ↓
Store Metadata
 ↓
AI Analysis
 ↓
Generate Documentation
 ↓
Export Reports

---

# Core Components

## Project Management

Purpose:

Logical container for a customer application.

Database Table:

projects

Stores:

- Name
- Description
- Repository URL
- Created Date

---

## Git Integration

Purpose:

Connect application with source repository.

Supported Providers:

- GitHub
- GitLab
- Bitbucket (future)

Responsibilities:

- Validate repository
- Clone repository
- Pull updates

---

## Source Scanner

Purpose:

Scan repository contents.

Responsibilities:

- Detect file types
- Build source inventory
- Store metadata

Tables:

source_files

---

## AI Analysis Engine

Purpose:

Understand business logic.

Responsibilities:

- Code summarization
- Dependency mapping
- Business rule extraction
- Complexity analysis

---

## Documentation Engine

Purpose:

Generate technical documents.

Outputs:

- System Overview
- Module Documentation
- API Documentation
- Modernization Recommendations

---

## Database Layer

Database:

PostgreSQL

ORM:

SQLAlchemy

Pattern:

API
 ↓
Service
 ↓
Repository
 ↓
Database

---

## Future Enhancements

- IBM i direct connection
- RPGLE parser
- COBOL parser
- Interactive architecture diagrams
- AI modernization assistant