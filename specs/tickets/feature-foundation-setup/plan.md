# Implementation Plan: Foundation & Project Setup

**Generated:** 2025-11-16
**Spec:** `specs/tickets/feature-foundation-setup/spec.yaml`
**Ticket Type:** Feature
**Estimated Effort:** 6-8 hours (High confidence)

---

## Executive Summary

This plan establishes the complete development foundation for the Zen GTD Backend API project. We will set up a production-ready development environment using Poetry for dependency management, Docker for PostgreSQL, and comprehensive quality tooling (ruff, mypy, pre-commit). The foundation includes a minimal FastAPI application with a /health endpoint, complete testing infrastructure with pytest and Faker, and thorough documentation for getting started.

This is Phase 0 of an 8-10 week MVP timeline. Without this foundation, subsequent phases (Core Infrastructure, Capture, Clarify, Organize, Engage, Review) cannot begin. The setup follows strict quality standards: type safety with mypy strict mode, >90% test coverage, and automated quality gates via pre-commit hooks.

**Key Deliverables:**
- Poetry-managed Python project with all dependencies installed
- Docker Compose running PostgreSQL 15 on localhost
- FastAPI app with working /health endpoint
- Complete test suite with passing integration test achieving >90% coverage
- Pre-commit hooks blocking bad code (ruff, mypy)
- README.md with Linux setup instructions
- CONTRIBUTING.md documenting development workflow

---

## Technical Decisions

### Decision 1: Poetry for Dependency Management
**Choice:** Use Poetry instead of pip-tools or other alternatives
**Rationale:**
- Modern all-in-one solution (dependency resolution + virtual env + package management)
- Better UX than pip-tools with lock file management
- Integrates well with pyproject.toml (single source of truth)
- Industry standard for modern Python projects
**Alternatives Considered:**
- pip-tools: More lightweight but requires separate venv management
- PDM/Hatch: Less mature ecosystem, smaller community

### Decision 2: Strict MyPy from Day One
**Choice:** Enable mypy strict mode immediately in pyproject.toml
**Rationale:**
- FastAPI + Pydantic 2.0 + SQLAlchemy 2.0 are exceptionally mypy-friendly
- Greenfield project makes strict typing easy (no legacy code to retrofit)
- Catches bugs at development time, not runtime
- Type hints are required per CLAUDE.md standards anyway
**Alternatives Considered:**
- Gradual typing: Would require tightening later, creating technical debt
- No type checking: Violates project standards and best practices

### Decision 3: Per-Test Database Isolation with SQLite
**Choice:** Each test gets a fresh SQLite database, not transaction rollback
**Rationale:**
- Complete isolation prevents test interdependencies
- SQLite is faster than PostgreSQL for test execution
- Acceptable performance for small test suite in Phase 0
- Simpler setup than managing PostgreSQL test database
**Alternatives Considered:**
- Transaction rollback: Faster but can miss transaction-related bugs
- Shared PostgreSQL test DB: Slower, requires Docker during tests

### Decision 4: Pre-commit Hooks Block Bad Commits
**Choice:** Configure pre-commit with ruff format, ruff check, and mypy
**Rationale:**
- Enforces quality standards automatically before code reaches repository
- Prevents "fix formatting" commits
- Catches type errors and linting issues immediately
- Aligns with CLAUDE.md quality gates
**Alternatives Considered:**
- CI-only checks: Slower feedback loop, allows bad code in commits
- Manual checks: Relies on discipline, inconsistent enforcement

### Decision 5: Docker PostgreSQL Only (FastAPI Runs Natively)
**Choice:** PostgreSQL runs in Docker, FastAPI runs on host machine
**Rationale:**
- Specified in CLAUDE.md local development setup
- Simpler debugging (no container complexity for application code)
- Faster reload cycles during development
- Matches production deployment strategy (Docker for services, not app)
**Alternatives Considered:**
- Everything in Docker: Slower development cycle, unnecessary complexity
- PostgreSQL on host: Requires local installation, harder to clean up

### Decision 6: Minimal /health Endpoint for Validation
**Choice:** Create simple /health endpoint returning {"status": "healthy"}
**Rationale:**
- Proves FastAPI app works end-to-end
- Provides test target for integration test
- Demonstrates testing infrastructure works
- Standard practice for API health checks
**Alternatives Considered:**
- No endpoint: Can't validate setup, no integration test target
- Complex endpoint: Out of scope for Phase 0, belongs in Phase 1

---

## File Structure

### New Files to Create

1. **`pyproject.toml`**
   - Purpose: Poetry configuration and dependency management
   - Key components: Tool configurations for poetry, ruff, mypy, pytest, coverage

2. **`.gitignore`**
   - Purpose: Exclude Python artifacts and caches from version control
   - Key components: __pycache__, *.pyc, .venv/, .env, .pytest_cache/, .mypy_cache/, htmlcov/

3. **`.env.example`**
   - Purpose: Template for environment variables
   - Key components: DATABASE_URL, SECRET_KEY, ALGORITHM, ENVIRONMENT, ALLOWED_ORIGINS

4. **`docker-compose.yml`**
   - Purpose: PostgreSQL 15 container for local development
   - Key components: postgres service, volume mapping, port exposure

5. **`.pre-commit-config.yaml`**
   - Purpose: Pre-commit hooks configuration
   - Key components: ruff format, ruff check, mypy hooks

6. **`app/__init__.py`**
   - Purpose: Mark app as Python package
   - Key components: Empty file

7. **`app/main.py`**
   - Purpose: FastAPI application entry point
   - Key components: FastAPI instance, CORS middleware, /health endpoint, error handlers

8. **`app/core/__init__.py`**
   - Purpose: Mark core as Python package
   - Key components: Empty file

9. **`app/core/config.py`**
   - Purpose: Pydantic settings for environment configuration
   - Key components: Settings class with BaseSettings, env var loading

10. **`app/api/__init__.py`**
    - Purpose: Mark api as Python package
    - Key components: Empty file

11. **`app/api/routers/__init__.py`**
    - Purpose: Mark routers as Python package
    - Key components: Empty file

12. **`app/models/__init__.py`**
    - Purpose: Mark models as Python package
    - Key components: Empty file

13. **`app/schemas/__init__.py`**
    - Purpose: Mark schemas as Python package
    - Key components: Empty file

14. **`app/services/__init__.py`**
    - Purpose: Mark services as Python package
    - Key components: Empty file

15. **`app/db/__init__.py`**
    - Purpose: Mark db as Python package
    - Key components: Empty file

16. **`tests/__init__.py`**
    - Purpose: Mark tests as Python package
    - Key components: Empty file

17. **`tests/conftest.py`**
    - Purpose: Pytest fixtures and configuration
    - Key components: test_db fixture (SQLite), test_client fixture (TestClient), cleanup fixtures

18. **`tests/test_health.py`**
    - Purpose: Integration test for /health endpoint
    - Key components: test_health_endpoint function

19. **`README.md`**
    - Purpose: Project documentation and setup instructions
    - Key components: Overview, installation, local dev setup, testing, API docs link

20. **`CONTRIBUTING.md`**
    - Purpose: Development workflow and contribution guidelines
    - Key components: Coding standards, commit format, feature-branch workflow, PR process

### Existing Files to Modify

No existing files to modify (greenfield project).

### Files to Reference for Patterns

1. **`CLAUDE.md`**
   - Pattern: Project structure, naming conventions, tech stack
   - Reason: Source of truth for architecture and standards

2. **`specs/tickets/feature-foundation-setup/spec.yaml`**
   - Pattern: Acceptance criteria and scope
   - Reason: Defines what "done" means for this ticket

---

## Data Models & API Contracts

### Type Definitions

```python
# app/core/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    database_url: str = "postgresql://gtd_user:gtd_password@localhost:5432/gtd_db"

    # Authentication (for future phases)
    secret_key: str
    algorithm: str = "HS256"

    # Environment
    environment: str = "development"

    # CORS
    allowed_origins: list[str] = ["http://localhost:3000"]

    class Config:
        env_file = ".env"
        case_sensitive = False


# app/schemas/health.py (optional, for future expansion)
from pydantic import BaseModel

class HealthResponse(BaseModel):
    """Health check response schema."""
    status: str
```

### API Contracts

**Endpoint: `GET /health`**

Request: None (GET request with no body)

Response (Success - 200):
```json
{
  "status": "healthy"
}
```

Response (Error - 500):
```json
{
  "detail": "Internal server error"
}
```

---

## Implementation Steps

Execute these steps in order. Each step has a clear outcome.

### Step 1: Initialize Git and Create .gitignore
**Outcome:** Git repository is clean with proper ignore rules

**Details:**
- Git is already initialized (confirmed .git/ exists)
- Create .gitignore with Python-specific excludes
- Add .mypy_cache/ as specified in requirements

**Code Example:**
```bash
# .gitignore content
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environments
.venv/
venv/
ENV/
env/

# IDE
.vscode/
.idea/
*.swp
*.swo

# Testing
.pytest_cache/
.coverage
htmlcov/
.tox/

# Type checking
.mypy_cache/
.dmypy.json
dmypy.json

# Environment
.env
.env.local

# Database
*.db
*.sqlite3

# OS
.DS_Store
Thumbs.db
```

**Validation:** Run `git status` and verify no unwanted files are tracked

---

### Step 2: Initialize Poetry Project
**Outcome:** Poetry is configured with pyproject.toml and dependencies installed

**Details:**
- Run `poetry init` interactively or create pyproject.toml directly
- Set Python version to ^3.11
- Configure project metadata (name, version, description)
- Add all dependencies from spec.yaml

**Code Example:**
```bash
# Initialize Poetry
poetry init --name gtd-backend --python "^3.11" --no-interaction

# Add core dependencies
poetry add "fastapi[all]>=0.104.0"
poetry add "uvicorn[standard]"
poetry add "sqlalchemy>=2.0"
poetry add "alembic>=1.12"
poetry add psycopg2-binary
poetry add "pydantic>=2.0"
poetry add "python-jose[cryptography]"
poetry add "passlib[bcrypt]"
poetry add python-multipart
poetry add python-dotenv
poetry add pydantic-settings

# Add dev dependencies
poetry add --group dev pytest
poetry add --group dev pytest-asyncio
poetry add --group dev pytest-cov
poetry add --group dev httpx
poetry add --group dev faker
poetry add --group dev ruff
poetry add --group dev mypy
poetry add --group dev pre-commit

# Install dependencies
poetry install
```

**Validation:** Run `poetry show` to verify all packages are installed

---

### Step 3: Configure Ruff, MyPy, and Pytest in pyproject.toml
**Outcome:** All quality tools are configured in single source of truth

**Details:**
- Add [tool.ruff] section with line-length 88, default rules
- Add [tool.mypy] section with strict = true
- Add [tool.pytest.ini_options] section with test paths and options
- Add [tool.coverage.run] section with >90% target

**Code Example:**
```toml
# Add to pyproject.toml after poetry init

[tool.ruff]
line-length = 88
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F", "I", "N", "W"]
ignore = []

[tool.mypy]
python_version = "3.11"
strict = true
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
disallow_any_generics = true
check_untyped_defs = true
no_implicit_optional = true
warn_redundant_casts = true
warn_unused_ignores = true
warn_no_return = true

[[tool.mypy.overrides]]
module = "tests.*"
disallow_untyped_defs = false

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = "test_*.py"
python_classes = "Test*"
python_functions = "test_*"
addopts = "-v --cov=app --cov-report=term-missing --cov-report=html"

[tool.coverage.run]
source = ["app"]
omit = ["*/tests/*", "*/__pycache__/*"]

[tool.coverage.report]
fail_under = 90
show_missing = true
```

**Validation:** Run `poetry run ruff --version`, `poetry run mypy --version`, `poetry run pytest --version`

---

### Step 4: Create Docker Compose for PostgreSQL
**Outcome:** PostgreSQL 15 running in Docker on localhost:5432

**Details:**
- Create docker-compose.yml with postgres:15 image
- Configure environment variables (POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB)
- Map port 5432 to host
- Create named volume for data persistence

**Code Example:**
```yaml
# docker-compose.yml
version: '3.8'

services:
  postgres:
    image: postgres:15
    container_name: gtd-postgres
    environment:
      POSTGRES_USER: gtd_user
      POSTGRES_PASSWORD: gtd_password
      POSTGRES_DB: gtd_db
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped

volumes:
  postgres_data:
```

**Validation:**
```bash
docker-compose up -d
docker-compose ps  # Should show postgres running
psql -h localhost -U gtd_user -d gtd_db  # Should connect
```

---

### Step 5: Create Environment Configuration Files
**Outcome:** .env.example template created, actual .env can be copied from it

**Details:**
- Create .env.example with all required variables and example values
- Document each variable with comments
- Ensure .env is in .gitignore (already done in Step 1)

**Code Example:**
```bash
# .env.example

# Database Configuration
DATABASE_URL=postgresql://gtd_user:gtd_password@localhost:5432/gtd_db

# Authentication (JWT)
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256

# Environment
ENVIRONMENT=development

# CORS (Comma-separated list)
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
```

**Validation:** Copy .env.example to .env and verify it's not tracked by git

---

### Step 6: Create Project Directory Structure
**Outcome:** All required directories and __init__.py files exist

**Details:**
- Create app/ with subdirectories: api/, models/, schemas/, services/, core/, db/
- Create app/api/routers/ subdirectory
- Create tests/ directory
- Create alembic/ directory (empty placeholder for Phase 1)
- Add __init__.py to each Python package directory

**Code Example:**
```bash
mkdir -p app/api/routers
mkdir -p app/models
mkdir -p app/schemas
mkdir -p app/services
mkdir -p app/core
mkdir -p app/db
mkdir -p tests
mkdir -p alembic

touch app/__init__.py
touch app/api/__init__.py
touch app/api/routers/__init__.py
touch app/models/__init__.py
touch app/schemas/__init__.py
touch app/services/__init__.py
touch app/core/__init__.py
touch app/db/__init__.py
touch tests/__init__.py
```

**Validation:** Run `tree app tests` to verify structure

---

### Step 7: Create Pydantic Settings Configuration
**Outcome:** app/core/config.py with environment variable loading

**Details:**
- Create Settings class inheriting from BaseSettings
- Define all environment variables as typed fields
- Set default values where appropriate
- Configure .env file loading

**Code Example:**
```python
# app/core/config.py
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    All settings can be overridden via environment variables.
    Defaults are suitable for local development.
    """

    # Database
    database_url: str = "postgresql://gtd_user:gtd_password@localhost:5432/gtd_db"

    # Authentication (JWT)
    secret_key: str = "dev-secret-key-change-in-production"
    algorithm: str = "HS256"

    # Environment
    environment: str = "development"

    # CORS
    allowed_origins: list[str] = ["http://localhost:3000", "http://localhost:8000"]

    class Config:
        env_file = ".env"
        case_sensitive = False


# Singleton instance
settings = Settings()
```

**Validation:** Run `poetry run python -c "from app.core.config import settings; print(settings.database_url)"`

---

### Step 8: Create FastAPI Application with /health Endpoint
**Outcome:** FastAPI app runs and /health endpoint returns JSON

**Details:**
- Create app/main.py with FastAPI instance
- Configure CORS middleware using settings
- Add /health GET endpoint returning {"status": "healthy"}
- Add basic exception handlers

**Code Example:**
```python
# app/main.py
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings


def create_application() -> FastAPI:
    """Create and configure FastAPI application.

    Returns:
        Configured FastAPI application instance.
    """
    app = FastAPI(
        title="Zen GTD Backend API",
        description="Backend API for GTD methodology implementation",
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Exception handlers
    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        """Handle uncaught exceptions."""
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )

    # Health check endpoint
    @app.get("/health")
    async def health_check() -> dict[str, str]:
        """Health check endpoint.

        Returns:
            Status indicating the service is healthy.
        """
        return {"status": "healthy"}

    return app


app = create_application()
```

**Validation:**
```bash
poetry run uvicorn app.main:app --reload
curl http://localhost:8000/health  # Should return {"status":"healthy"}
```

---

### Step 9: Create Pytest Configuration and Fixtures
**Outcome:** tests/conftest.py with test_db and test_client fixtures

**Details:**
- Create conftest.py with pytest fixtures
- Implement test_db fixture that creates fresh SQLite database per test
- Implement test_client fixture using FastAPI TestClient
- Add cleanup fixtures to ensure test isolation

**Code Example:**
```python
# tests/conftest.py
from typing import Generator
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from app.main import app


@pytest.fixture
def test_db() -> Generator[Session, None, None]:
    """Create a fresh SQLite database for each test.

    This ensures complete test isolation - each test gets its own
    database that is destroyed after the test completes.

    Yields:
        SQLAlchemy session connected to test database.
    """
    # Create in-memory SQLite database
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
    )

    # Create session factory
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    # Create all tables (will be needed in Phase 1)
    # Base.metadata.create_all(bind=engine)

    # Create session
    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        engine.dispose()


@pytest.fixture
def test_client() -> Generator[TestClient, None, None]:
    """Create FastAPI test client.

    Yields:
        TestClient instance for making HTTP requests to the app.
    """
    with TestClient(app) as client:
        yield client
```

**Validation:** Run `poetry run pytest --collect-only` to verify fixtures are discovered

---

### Step 10: Create Integration Test for /health Endpoint
**Outcome:** tests/test_health.py with passing test

**Details:**
- Create test_health_endpoint function
- Use test_client fixture to make GET request to /health
- Assert status code 200 and correct JSON response
- Verify test passes and coverage is >90%

**Code Example:**
```python
# tests/test_health.py
from fastapi.testclient import TestClient


def test_health_endpoint(test_client: TestClient) -> None:
    """Test /health endpoint returns healthy status.

    Verifies:
    - Endpoint returns 200 OK
    - Response contains correct JSON structure
    - Status is "healthy"
    """
    # Act
    response = test_client.get("/health")

    # Assert
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_health_endpoint_structure(test_client: TestClient) -> None:
    """Test /health endpoint response has required fields.

    Verifies the response structure matches expected schema.
    """
    # Act
    response = test_client.get("/health")
    data = response.json()

    # Assert
    assert "status" in data
    assert isinstance(data["status"], str)
    assert data["status"] == "healthy"
```

**Validation:** Run `poetry run pytest -v --cov` and verify >90% coverage

---

### Step 11: Configure Pre-commit Hooks
**Outcome:** Pre-commit hooks installed and blocking bad commits

**Details:**
- Create .pre-commit-config.yaml with ruff and mypy hooks
- Install pre-commit hooks into git
- Test that hooks block commits with formatting/type errors

**Code Example:**
```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.1.6
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.7.1
    hooks:
      - id: mypy
        additional_dependencies: [pydantic>=2.0, pydantic-settings]
        args: [--strict, --ignore-missing-imports]
```

**Installation:**
```bash
poetry run pre-commit install
```

**Validation:**
```bash
# Test that hooks work
echo "x=1" > test_bad.py
git add test_bad.py
git commit -m "test"  # Should be blocked by pre-commit hooks
rm test_bad.py
```

---

### Step 12: Create README.md
**Outcome:** Complete README with setup instructions for Linux

**Details:**
- Project overview section
- Prerequisites (Python 3.11+, Docker, Poetry)
- Installation steps
- Local development setup
- Running tests
- API documentation links

**Code Example:**
```markdown
# Zen GTD Backend API

Backend API for a complete, minimalist GTD (Getting Things Done) methodology implementation that serves web, mobile, and CLI clients.

## Overview

The Zen GTD Backend is a FastAPI-based API that provides the backend foundation for the only GTD system that offers true cross-platform simplicity - enabling users to capture, organize, and review their tasks the GTD way, anywhere, without complexity or feature bloat.

**Key Features:**
- Workflow-centric API design mapping to GTD phases (Capture, Clarify, Organize, Engage, Review)
- Type-safe with Pydantic 2.0 and strict mypy checking
- >90% test coverage with pytest
- Production-ready code quality with ruff and pre-commit hooks

## Prerequisites

- **Python 3.11+** - [Install Python](https://www.python.org/downloads/)
- **Docker** - [Install Docker](https://docs.docker.com/get-docker/)
- **Poetry** - [Install Poetry](https://python-poetry.org/docs/#installation)

## Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd gtd-backend
   ```

2. **Install dependencies:**
   ```bash
   poetry install
   ```

3. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Start PostgreSQL:**
   ```bash
   docker-compose up -d
   ```

## Local Development

1. **Activate Poetry shell:**
   ```bash
   poetry shell
   ```

2. **Run the development server:**
   ```bash
   uvicorn app.main:app --reload
   ```

3. **Access the API:**
   - API: http://localhost:8000
   - Interactive docs: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## Running Tests

```bash
# Run all tests with coverage
poetry run pytest --cov

# Run specific test file
poetry run pytest tests/test_health.py

# Run with verbose output
poetry run pytest -v

# Generate HTML coverage report
poetry run pytest --cov --cov-report=html
# Open htmlcov/index.html in browser
```

## Code Quality

```bash
# Format code
poetry run ruff format .

# Check linting
poetry run ruff check .

# Type checking
poetry run mypy .

# Run all checks (pre-commit)
poetry run pre-commit run --all-files
```

## Project Structure

```
gtd-backend/
├── app/
│   ├── api/
│   │   └── routers/       # API route handlers
│   ├── core/              # Config, settings, database
│   ├── db/                # Database utilities
│   ├── models/            # SQLAlchemy ORM models
│   ├── schemas/           # Pydantic schemas
│   └── services/          # Business logic layer
├── tests/                 # Test suites
├── alembic/              # Database migrations
├── docker-compose.yml    # PostgreSQL container
└── pyproject.toml        # Dependencies and config
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development workflow and coding standards.

## License

[Your License Here]
```

**Validation:** Verify README renders correctly and all links work

---

### Step 13: Create CONTRIBUTING.md
**Outcome:** Development workflow documented

**Details:**
- Coding standards reference (ruff, mypy, type hints)
- Commit message format with examples
- Feature-branch workflow
- Self-review PR process
- Quality checks before creating PR

**Code Example:**
```markdown
# Contributing to Zen GTD Backend

## Development Workflow

We use a feature-branch workflow with self-review via pull requests.

### 1. Create Feature Branch

```bash
git checkout main
git pull origin main
git checkout -b feature/descriptive-name
```

**Branch naming:**
- `feature/` - New features
- `fix/` - Bug fixes
- `docs/` - Documentation updates
- `refactor/` - Code refactoring
- `test/` - Test additions/updates

### 2. Make Changes

Develop your feature with frequent, well-formatted commits.

### 3. Run Quality Checks

Before creating a PR, ensure all checks pass:

```bash
# Format code
poetry run ruff format .

# Check linting
poetry run ruff check .

# Type checking
poetry run mypy .

# Run tests
poetry run pytest --cov

# Or run pre-commit on all files
poetry run pre-commit run --all-files
```

### 4. Create Pull Request

Even for solo work, create PRs for self-review:

```bash
git push -u origin feature/descriptive-name
```

Then create PR on GitHub/GitLab.

**PR Checklist:**
- ✅ All tests pass
- ✅ Test coverage >90%
- ✅ No type errors (mypy)
- ✅ No linting errors (ruff)
- ✅ Code formatted (ruff format)
- ✅ Documentation updated if needed

### 5. Self-Review

Review your own PR:
- Check the full diff
- Verify changes make sense
- Look for potential issues
- Ensure commit messages are clear

### 6. Merge

Once satisfied, merge to main:

```bash
git checkout main
git merge feature/descriptive-name
git push origin main
```

## Coding Standards

### Code Style

- **Formatter:** ruff (88 character line length)
- **Linter:** ruff (all default rules)
- **Type Checking:** mypy (strict mode)
- **Type hints:** Required for all functions
- **Docstrings:** Required for public APIs (services, routers)

### Naming Conventions

- **Python code:** `snake_case` - functions, variables, modules
- **Classes:** `PascalCase` - Pydantic schemas, SQLAlchemy models
- **Constants:** `UPPER_SNAKE_CASE` - enums, constants
- **Database:** `snake_case` - tables, columns
- **API URLs:** `kebab-case` - `/api/gtd/next-actions`

### Commit Message Format

```
type(scope): short description

Optional longer description if needed

Optional issue reference
```

**Types:**
- `feat` - New feature
- `fix` - Bug fix
- `docs` - Documentation changes
- `style` - Code style/formatting (no logic change)
- `refactor` - Code refactoring
- `test` - Adding or updating tests
- `chore` - Maintenance tasks (dependencies, config)
- `perf` - Performance improvements
- `security` - Security fixes

**Examples:**
```
feat(health): add /health endpoint for status checks
test(health): add integration test for health endpoint
chore(deps): upgrade FastAPI to 0.104.1
docs(readme): update local development setup instructions
```

## Testing Standards

- **Framework:** pytest + httpx + Faker
- **Coverage:** >90% required
- **Test types:**
  - Unit tests: Service layer business logic
  - Integration tests: API endpoints with database
  - E2E tests: Complete workflows

### Writing Tests

```python
def test_feature_name(test_client):
    """Test description.

    Verifies:
    - Expected behavior 1
    - Expected behavior 2
    """
    # Arrange
    setup_data = {...}

    # Act
    response = test_client.get("/endpoint")

    # Assert
    assert response.status_code == 200
    assert response.json() == expected_data
```

## Questions?

Open an issue or reach out to the maintainers.
```

**Validation:** Verify CONTRIBUTING.md renders correctly

---

## Test Cases

### Unit Tests

Since this is Phase 0 (foundation), we have minimal business logic. Unit tests will be added in Phase 1 for service layer.

### Integration Tests

**Test 1: `test_health_endpoint`**
```python
def test_health_endpoint(test_client: TestClient) -> None:
    """Test /health endpoint returns healthy status."""
    # Arrange - no setup needed

    # Act
    response = test_client.get("/health")

    # Assert
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}
```

**Test 2: `test_health_endpoint_structure`**
```python
def test_health_endpoint_structure(test_client: TestClient) -> None:
    """Test /health endpoint response structure."""
    # Act
    response = test_client.get("/health")
    data = response.json()

    # Assert
    assert "status" in data
    assert isinstance(data["status"], str)
    assert data["status"] == "healthy"
```

**Test 3: `test_cors_headers`**
```python
def test_cors_headers(test_client: TestClient) -> None:
    """Test CORS middleware is configured."""
    # Act
    response = test_client.options(
        "/health",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
        }
    )

    # Assert
    assert response.status_code == 200
    assert "access-control-allow-origin" in response.headers
```

### Expected Test Coverage
- Unit test coverage: N/A (no business logic yet)
- Integration test coverage: 100% for /health endpoint
- Overall coverage: >90% (should be ~95% for app/main.py and app/core/config.py)

---

## Error Handling

### Error Scenario 1: Uncaught Exception in Endpoint
**Trigger:** Unexpected exception raised in route handler
**Error Message:** `{"detail": "Internal server error"}`
**HTTP Status:** 500
**Recovery:** Global exception handler catches and returns generic error
**User Impact:** User sees 500 error, actual error logged server-side

### Error Scenario 2: Invalid Environment Variable
**Trigger:** Missing or malformed SECRET_KEY in .env
**Error Message:** Pydantic validation error at startup
**HTTP Status:** N/A (startup failure)
**Recovery:** Application fails to start, error printed to console
**User Impact:** Developer must fix .env before app starts

### Error Scenario 3: PostgreSQL Not Running
**Trigger:** Docker container not started, app tries to connect to DB
**Error Message:** Connection refused
**HTTP Status:** N/A (startup failure for future phases with DB connection)
**Recovery:** In Phase 0, no DB connection yet; in Phase 1, startup will fail
**User Impact:** Developer must run `docker-compose up -d`

### Logging Requirements
- **Info level:** Application startup, configuration loaded
- **Warning level:** Deprecated features, non-critical issues
- **Error level:** Exceptions caught by global handler, startup failures

---

## Integration Points

### Integration 1: PostgreSQL Database
**Connection Point:** SQLAlchemy engine (Phase 1)
**Data Flow:** App reads/writes user and task data
**Dependencies:** PostgreSQL 15 running in Docker
**Error Handling:** Connection pooling, retry logic (Phase 1)

### Integration 2: FastAPI Dependency Injection
**Connection Point:** Route handlers use `Depends()` for database sessions and auth
**Data Flow:** Dependencies injected into route functions
**Dependencies:** SQLAlchemy session factory (Phase 1)
**Error Handling:** FastAPI handles dependency injection errors automatically

---

## Dependencies

### New Dependencies to Install

```toml
# Core Framework
fastapi = ">=0.104.0"  # Web framework with validation
uvicorn = {extras = ["standard"], version = "*"}  # ASGI server
sqlalchemy = ">=2.0"  # ORM
alembic = ">=1.12"  # Database migrations
psycopg2-binary = "*"  # PostgreSQL driver
pydantic = ">=2.0"  # Schema validation (included with FastAPI)
pydantic-settings = "*"  # Settings management

# Authentication (for future phases)
python-jose = {extras = ["cryptography"], version = "*"}  # JWT handling
passlib = {extras = ["bcrypt"], version = "*"}  # Password hashing
python-multipart = "*"  # OAuth2 password flow

# Utilities
python-dotenv = "*"  # Environment variable management

[tool.poetry.group.dev.dependencies]
# Testing
pytest = "*"  # Test framework
pytest-asyncio = "*"  # Async test support
pytest-cov = "*"  # Coverage reporting
httpx = "*"  # Async HTTP client for testing
faker = "*"  # Test data generation

# Code Quality
ruff = "*"  # Formatter and linter
mypy = "*"  # Type checking
pre-commit = "*"  # Git hooks for quality
```

**Installation:**
```bash
# All dependencies are installed via poetry install
poetry install
```

### Existing Dependencies to Leverage
None (greenfield project).

### Version Constraints
- Python: ^3.11 (for performance and typing improvements)
- FastAPI: >=0.104.0 (latest stable with Pydantic 2.0 support)
- SQLAlchemy: >=2.0 (modern API with better type hints)
- Pydantic: >=2.0 (required by FastAPI 0.104+)

---

## Effort Estimation

| Activity              | Estimated Time | Assumptions |
|-----------------------|----------------|-------------|
| Poetry setup + deps   | 0.5 hours      | Poetry already installed, no conflicts |
| Docker PostgreSQL     | 0.5 hours      | Docker already installed and running |
| Directory structure   | 0.5 hours      | Straightforward file creation |
| Config files          | 1 hour         | .env, pyproject.toml, ruff/mypy config |
| FastAPI app + /health | 1 hour         | Simple endpoint, basic CORS setup |
| Test infrastructure   | 1.5 hours      | conftest.py fixtures, test setup |
| Integration tests     | 0.5 hours      | Two simple tests for /health |
| Pre-commit hooks      | 0.5 hours      | Config + installation + testing |
| Documentation         | 1 hour         | README + CONTRIBUTING |
| Validation/debugging  | 1 hour         | Run all checks, fix issues |
| **Total**             | **8 hours**    | **1 working day** |

**Key Assumptions:**
1. Developer has Python 3.11+, Docker, and Poetry already installed
2. No conflicts with existing system packages
3. Developer is familiar with FastAPI, pytest, and Poetry basics
4. PostgreSQL container starts without issues
5. No unexpected mypy strict mode issues (FastAPI stack is mypy-friendly)

**Risks to Estimate:**
- **mypy strict mode issues:** Could add +1-2 hours if complex type errors arise
  - Mitigation: FastAPI + Pydantic 2.0 are well-typed, minimal risk
- **Pre-commit hook configuration:** Could add +0.5 hours if hooks conflict
  - Mitigation: Using standard hooks with minimal customization
- **Docker networking issues:** Could add +0.5 hours if PostgreSQL connection fails
  - Mitigation: Standard docker-compose setup, well-documented
- **Poetry dependency conflicts:** Could add +1 hour if version resolution fails
  - Mitigation: Using latest stable versions, minimal risk

**Confidence Level:** High (±20%)
- Familiar technology stack
- Clear requirements with no unknowns
- Greenfield project (no legacy code to work around)
- All tools well-documented

---

## Definition of Done

- ✅ Poetry initialized with pyproject.toml containing all dependencies
- ✅ All dependencies installed successfully via `poetry install`
- ✅ Docker Compose running PostgreSQL 15 on localhost:5432
- ✅ .env.example created with all required environment variables documented
- ✅ .gitignore excludes Python artifacts and .mypy_cache/
- ✅ Project directory structure matches CLAUDE.md specification
- ✅ app/core/config.py loads settings from environment variables
- ✅ app/main.py creates FastAPI app with CORS middleware
- ✅ GET /health endpoint returns {"status": "healthy"}
- ✅ tests/conftest.py provides test_db and test_client fixtures
- ✅ tests/test_health.py contains passing integration tests
- ✅ Test coverage >90% (`poetry run pytest --cov`)
- ✅ Ruff formatting passes (`poetry run ruff format . && poetry run ruff check .`)
- ✅ MyPy type checking passes in strict mode (`poetry run mypy .`)
- ✅ Pre-commit hooks installed and blocking bad commits
- ✅ Pre-commit hooks tested by attempting bad commit
- ✅ README.md complete with Linux setup instructions
- ✅ CONTRIBUTING.md documents feature-branch workflow
- ✅ Application starts successfully (`uvicorn app.main:app --reload`)
- ✅ Health check accessible at http://localhost:8000/health
- ✅ API docs accessible at http://localhost:8000/docs

---

*Generated by CDD Framework /plan command - Planner persona*
*Spec: specs/tickets/feature-foundation-setup/spec.yaml*
