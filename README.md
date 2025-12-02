# Teste Leo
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
