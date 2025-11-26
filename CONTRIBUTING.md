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
