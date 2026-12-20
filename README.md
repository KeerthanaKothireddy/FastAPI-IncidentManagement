# Incident Management API | FastAPI

An Incident Management backend project for managing incidents, users, teams, assignments, and comments.

> **Note:** This README is a setup template based on the project context. Check module paths, dependencies, API routes, and environment variable names against the actual repository before publishing.

## Features

- User and role management
- Team management
- Incident creation and tracking
- Incident assignments and comments
- Authentication and role-based authorization

## Technology

- Python and FastAPI
- PostgreSQL
- REST APIs
- Automated testing

## Getting started

### 1. Clone the repository

```bash
git clone <REPOSITORY_URL>
cd <REPOSITORY_DIRECTORY>
```

### 2. Create and activate a virtual environment

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS/Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a local `.env` file if supported by the application's configuration. Example values:

```dotenv
DATABASE_URL=postgresql://USERNAME:PASSWORD@localhost:5432/incident_management
JWT_SECRET_KEY=replace-with-a-strong-random-secret
```

The Django version may use separate `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT` settings instead. Use the names expected by your configuration. Never commit `.env` or real credentials.

### 5. Apply database migrations

```bash
alembic upgrade head
```

### 6. Run the API

```bash
uvicorn app.main:app --reload
```

> Adjust the application import path or entry point to match this repository.

## API modules

| Module | Purpose |
| --- | --- |
| Authentication | Login and token handling |
| Users | User accounts and roles |
| Teams | Team records |
| Incidents | Incident lifecycle and assignments |
| Comments | Discussion on incidents |

Exact routes and HTTP methods should be documented from the implemented route definitions.

## Tests

```bash
pytest
```

## Deployment notes

For Azure App Service, configure production secrets and database settings as application environment variables. Apply database migrations in the deployment workflow and configure a production-appropriate startup command for this framework. Do not use the development server in production.

## Security

- Keep secrets outside source control.
- Validate incoming requests.
- Enforce authorization for protected endpoints.
- Restrict database access and use secure production settings.

## License

Add a license file if you intend to distribute this project under an open-source license.
