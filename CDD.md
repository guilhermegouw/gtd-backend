# Project Constitution

> This file serves as the foundational context for all AI-assisted development in this project.
> Complete this constitution to enable powerful, context-aware AI collaboration.

## Project Overview

**Project:** Zen GTD - Backend API

**Purpose:** Backend API for a complete, minimalist GTD (Getting Things Done) methodology implementation that serves web, mobile, and CLI clients

**Target Users:** GTD practitioners who need a consistent experience across all their devices and are frustrated with current tools' complexity and fragmentation

**Business Domain:** Productivity and Personal Knowledge Management

**Core Value Proposition:** The backend foundation for the only GTD system that provides true cross-platform simplicity - enabling users to capture, organize, and review their tasks the GTD way, anywhere, without complexity or feature bloat

## Architecture & Design Patterns

**Architecture Type:** Monolithic API-only backend with workflow-centric design

**Design Patterns:**
- **Service Layer Pattern**: Business logic for GTD workflows (CaptureService, ClarifyService, etc.) separated from route handlers
- **Dependency Injection**: FastAPI's dependency system for database sessions and authentication
- **Pydantic Schemas**: Request/response validation and serialization separate from SQLAlchemy models

**Code Organization:**
```
/gtd-backend
  /app
    /api
      /routers           # Workflow-centric route handlers
        /capture.py      # Phase 1: Capture endpoints
        /clarify.py      # Phase 2: Clarify endpoints
        /organize.py     # Phase 3: Organize endpoints (list views)
        /engage.py       # Phase 4: Engage endpoints (filtering, completion)
        /review.py       # Phase 5: Review workflow endpoints
      /dependencies.py   # Shared dependencies (auth, db session)
    /models              # SQLAlchemy ORM models
      /task.py
      /project.py
      /context.py
      /review.py
    /schemas             # Pydantic request/response schemas
      /task.py
      /project.py
      /context.py
      /review.py
    /services            # Business logic layer
      /capture_service.py
      /clarify_service.py
      /organize_service.py
      /engage_service.py
      /review_service.py
    /core                # Config, settings, database setup
      /config.py
      /database.py
    /db                  # Database utilities
      /base.py           # SQLAlchemy Base, session factory
  /alembic               # Database migrations
  /tests                 # Test suites
  main.py                # FastAPI app entry point
  pyproject.toml         # Dependencies
  docker-compose.yml     # PostgreSQL for local development
```

**Key Architectural Decisions:**
- **Workflow-first API design**: Endpoints map to GTD phases (capture, clarify, organize, engage, review), not just CRUD resources
- **Service layer for business logic**: Route handlers are thin, services contain GTD workflow logic
- **SQLAlchemy + Alembic**: ORM for models, Alembic for schema migrations
- **PostgreSQL**: Primary database for production and local development
- **Type safety**: Pydantic schemas for validation, SQLAlchemy models with type hints
- **Synchronous database operations**: Using psycopg2-binary for simplicity, can migrate to async (asyncpg) if performance requires

**Integration Points:**
- PostgreSQL database
- FastAPI dependency injection system
- Pydantic for schema validation
- SQLAlchemy ORM for data access
- Alembic for migrations
- Google OAuth2 for authentication (future)

## Technology Stack & Constraints

**Primary Language:**
Python 3.11+

**Framework:**
FastAPI 0.104+ (async-capable, type-safe API framework)

**Database:**
PostgreSQL 15+

**ORM & Migrations:**
- SQLAlchemy 2.0+ (ORM with type hints)
- Alembic 1.12+ (database migrations)

**Deployment:**
Hostinger VPS with Docker

**Key Dependencies:**

**Core Framework:**
- `fastapi[all]` 0.104+ - Web framework with validation
- `uvicorn[standard]` - ASGI server
- `sqlalchemy` 2.0+ - ORM
- `alembic` 1.12+ - Database migrations
- `psycopg2-binary` - PostgreSQL driver (synchronous)
- `pydantic` 2.0+ - Schema validation (included with FastAPI)

**Authentication:**
- `python-jose[cryptography]` - JWT token handling
- `passlib[bcrypt]` - Password hashing
- `python-multipart` - OAuth2 password flow support
- `authlib` or `google-auth-oauthlib` - Google OAuth2 integration

**Testing:**
- `pytest` - Test framework
- `pytest-asyncio` - Async test support
- `httpx` - Async HTTP client for API testing
- `faker` - Test data generation
- `pytest-cov` - Coverage reporting

**Development:**
- `ruff` - Formatter, linter, import sorter (all-in-one)
- `mypy` - Type checking
- `pre-commit` - Git hooks for code quality
- `docker` + `docker-compose` - PostgreSQL for local development

**Utilities:**
- `python-dotenv` - Environment variable management

**Version Constraints:**
- Python 3.11+ for performance, typing improvements, and better async support
- FastAPI 0.104+ for latest stable features and Pydantic 2.0 support
- SQLAlchemy 2.0+ for modern API and better type hints
- PostgreSQL 15+ for latest performance and features

**Performance Requirements:**
- <200ms API response time for 95% of task operations
- <5s cold start for backend API
- 99.9% uptime for production deployment
- Efficient database queries (use indexes, avoid N+1 queries)

**Security Requirements:**
- Google OAuth2 + JWT tokens for authentication
- Secure password hashing with bcrypt
- User data isolation and row-level access control
- HTTPS only in production
- Input validation via Pydantic schemas
- SQL injection prevention via SQLAlchemy ORM
- No tracking or analytics by default (privacy-first)
- Environment-based secrets management (no hardcoded credentials)

**Local Development Setup:**
- Docker Compose **only for PostgreSQL** (no local PostgreSQL installation needed)
- FastAPI runs natively on local machine: `uvicorn app.main:app --reload`
- Simple docker-compose.yml with PostgreSQL 15 container

## Development Standards

**Code Style:**
- `ruff` - All-in-one formatter, linter, import sorter (replaces black + isort + flake8)
- `mypy` - Static type checking
- Type hints required for all functions
- Docstrings required for public APIs (services, routers)
- Line length: 88 characters (ruff default)

**Testing Standards:**
- **Framework**: `pytest` + `pytest-asyncio` + `httpx`
- **Coverage target**: >90% overall coverage
- **Test types**:
  - **Unit tests**: Service layer business logic, pure functions, edge cases
  - **Integration tests**: API endpoints with database, full request/response cycles (primary focus)
  - **E2E tests**: Complete GTD workflows (capture → clarify → organize → engage → review)
- **Database**: Use test database or SQLite for faster test execution
- **Fixtures**: Reusable test data with `pytest` fixtures and `faker`

**Pre-commit Hooks:**
Pre-commit enforces quality standards **before commit** (blocks commit on failure):
- ✅ Code formatting (`ruff format`)
- ✅ Linting (`ruff check`)
- ✅ Type checking (`mypy`)
- ✅ Import sorting (handled by `ruff`)

**Definition of Done:**
- Code written and tested
- All three test types written (unit + integration + e2e for features)
- Tests passing with >90% coverage
- No type errors (`mypy` passes)
- No linting errors (`ruff` passes)
- Code formatted (`ruff format`)
- Documentation updated (API docs, README if needed)
- No console errors or warnings

**Quality Gates:**
- All automated tests passing (`pytest`)
- Code coverage >90% (`pytest-cov`)
- No security vulnerabilities (`bandit` or `safety` check)
- Type checking passes (`mypy`)
- Linting passes (`ruff check`)
- Code formatted (`ruff format`)

## Team Conventions

**Naming Conventions:**

**Python code (functions, variables, modules):**
- `snake_case` - `clarify_task()`, `task_service`, `user_id`, `capture_service.py`

**Database (tables, columns):**
- `snake_case` - `tasks`, `projects`, `project_id`, `created_at`, `context_name`

**API URLs:**
- `kebab-case` - `/api/gtd/next-actions`, `/api/gtd/clarify-task`, `/api/reviews/weekly`

**Python classes (Pydantic schemas, SQLAlchemy models):**
- `PascalCase` - `TaskCreate`, `TaskResponse`, `ClarifyRequest`, `Task`, `Project`, `Context`

**Constants and enums:**
- `UPPER_SNAKE_CASE` - `TaskStatus.INBOX`, `MAX_DESCRIPTION_LENGTH`

**Branching Strategy:**
- `main` - Production-ready code, always deployable
- `feature/*` - Individual feature development (e.g., `feature/clarify-workflow`, `feature/review-api`)
- Merge `feature/*` → `main` when ready to deploy

**Commit Message Format:**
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
feat(clarify): add multi-step project creation logic
fix(engage): correct next-actions filtering by context
test(capture): add edge case for empty task description
docs(readme): update local development setup
chore(deps): upgrade FastAPI to 0.104.1
```

**Workflow:**
1. Create feature branch from main: `git checkout -b feature/review-api`
2. Develop with frequent commits following commit message format
3. Run tests locally: `pytest`
4. Run quality checks: `ruff check`, `mypy`, `ruff format --check`
5. Merge to main when feature is complete and tested
6. Deploy to Hostinger VPS (Docker-based deployment)

**Communication & Documentation:**
- **README.md** - Setup instructions, architecture overview, getting started
- **API Documentation** - Auto-generated by FastAPI (OpenAPI/Swagger UI at `/docs`)
- **Code comments** - For complex business logic, GTD-specific rules
- **Future**: CDD documentation workflow (deferred for now)

---
*Generated by CDD Framework - Learn more: https://github.com/guilhermegouw/context-driven-documentation*
