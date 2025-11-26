# Zen GTD Backend API - Implementation Roadmap

> Comprehensive roadmap for building the Zen GTD Backend API from scratch

## Project Status
**Current Phase:** Foundation & Setup
**Started:** 2025-11-16
**Target MVP:** 8-10 weeks from start

---

## Phase 0: Foundation & Project Setup (Week 1)

### 0.1 Development Environment Setup
- [ ] Initialize Python project structure
  - Create virtual environment (Python 3.11+)
  - Setup `pyproject.toml` with Poetry or pip-tools
  - Configure dependency management
- [ ] Setup Docker environment
  - Create `docker-compose.yml` for PostgreSQL 15
  - Configure environment variables (`.env.example`)
  - Document local development setup
- [ ] Initialize Git repository
  - Configure `.gitignore` for Python projects
  - Setup branch protection rules
  - Create initial commit structure

### 0.2 Code Quality Tools
- [ ] Configure Ruff
  - Setup `ruff.toml` or `pyproject.toml` config
  - Configure formatting rules (88 char line length)
  - Setup linting rules
- [ ] Configure mypy
  - Create `mypy.ini` or add to `pyproject.toml`
  - Enable strict type checking
  - Configure exclusions if needed
- [ ] Setup pre-commit hooks
  - Install pre-commit framework
  - Configure hooks: ruff format, ruff check, mypy
  - Test hook functionality

### 0.3 Testing Infrastructure
- [ ] Configure pytest
  - Create `pytest.ini` or add to `pyproject.toml`
  - Setup test directory structure
  - Configure test database (SQLite for tests)
- [ ] Setup coverage reporting
  - Configure pytest-cov
  - Set coverage targets (>90%)
  - Setup coverage reports

### 0.4 Documentation
- [ ] Create comprehensive README.md
  - Project overview
  - Installation instructions
  - Local development setup
  - Running tests
  - API documentation link
- [ ] Create CONTRIBUTING.md
  - Coding standards
  - Commit message format
  - PR process

**Deliverables:**
- ✅ Working local development environment
- ✅ All quality tools configured and tested
- ✅ Documentation for getting started
- ✅ Pre-commit hooks blocking bad commits

---

## Phase 1: Core Infrastructure (Week 2)

### 1.1 Database Layer
- [ ] Setup SQLAlchemy Base
  - Create `app/db/base.py` with declarative base
  - Configure session factory
  - Setup database connection management
- [ ] Configure Alembic
  - Initialize Alembic (`alembic init`)
  - Configure `alembic.ini` for migrations
  - Create initial migration script
  - Test migration up/down

### 1.2 FastAPI Application Foundation
- [ ] Create main FastAPI app
  - Create `app/main.py` with FastAPI instance
  - Configure CORS middleware
  - Setup basic error handlers
  - Add health check endpoint (`/health`)
- [ ] Setup configuration management
  - Create `app/core/config.py` with Pydantic BaseSettings
  - Environment-based configuration (dev/test/prod)
  - Database URL configuration
  - Secret key management

### 1.3 Database Models - Core Entities
- [ ] User model (`app/models/user.py`)
  - Fields: id, email, hashed_password, created_at, updated_at
  - Indexes on email (unique)
  - Relationships setup
- [ ] Task model (`app/models/task.py`)
  - Fields: id, user_id, title, description, status, created_at, updated_at
  - Status enum: INBOX, NEXT_ACTION, WAITING, SOMEDAY_MAYBE, COMPLETED
  - Foreign key to User
  - Indexes on user_id, status
- [ ] Initial migration
  - Create migration for User and Task tables
  - Apply migration to test database
  - Verify schema

### 1.4 Basic Authentication (Simple JWT for MVP)
- [ ] Create authentication dependencies
  - Password hashing utilities (bcrypt)
  - JWT token creation/verification
  - `get_current_user` dependency for protected routes
- [ ] Auth schemas (`app/schemas/auth.py`)
  - UserCreate, UserLogin, Token, TokenData
- [ ] Auth endpoints (`app/api/routers/auth.py`)
  - POST `/api/auth/register` - Create new user
  - POST `/api/auth/login` - Login and get JWT token
  - GET `/api/auth/me` - Get current user info

**Deliverables:**
- ✅ Database models for User and Task
- ✅ Working authentication system
- ✅ Database migrations setup
- ✅ Basic FastAPI app running locally

---

## Phase 2: GTD Phase 1 - Capture (Week 3)

### 2.1 Capture Service Layer
- [ ] Create `app/services/capture_service.py`
  - `capture_task(db, user_id, title, description)` - Create task in INBOX
  - `get_inbox_items(db, user_id)` - Retrieve all inbox items
  - `get_inbox_count(db, user_id)` - Get count of inbox items
  - Business logic: Tasks start in INBOX status by default

### 2.2 Capture Schemas
- [ ] Create `app/schemas/task.py`
  - `TaskCreate` - title (required), description (optional)
  - `TaskResponse` - Full task data with id, timestamps
  - `TaskInboxList` - List of inbox tasks

### 2.3 Capture API Endpoints
- [ ] Create `app/api/routers/capture.py`
  - POST `/api/gtd/capture` - Capture new task to inbox
  - GET `/api/gtd/inbox` - Get all inbox items
  - GET `/api/gtd/inbox/count` - Get inbox count

### 2.4 Testing
- [ ] Unit tests for capture_service
  - Test task creation
  - Test inbox retrieval
  - Test empty inbox
- [ ] Integration tests for capture endpoints
  - Test POST /capture with valid data
  - Test GET /inbox returns correct data
  - Test authentication required
- [ ] E2E test: Capture workflow
  - Register user → capture task → verify in inbox

**Deliverables:**
- ✅ Working Capture API endpoints
- ✅ Capture service with business logic
- ✅ >90% test coverage for Capture phase

---

## Phase 3: GTD Phase 2 - Clarify (Week 4)

### 3.1 Extend Database Models
- [ ] Add Project model (`app/models/project.py`)
  - Fields: id, user_id, name, description, created_at, updated_at
  - Foreign key to User
  - Indexes on user_id
- [ ] Add Context model (`app/models/context.py`)
  - Fields: id, user_id, name, created_at
  - Foreign key to User
  - Indexes on user_id
- [ ] Update Task model
  - Add fields: project_id (nullable), context_id (nullable), due_date (nullable), priority
  - Add is_actionable, is_multi_step boolean fields
  - Add relationships to Project and Context

### 3.2 Clarify Service Layer
- [ ] Create `app/services/clarify_service.py`
  - `clarify_task(db, task_id, is_actionable, is_multi_step, ...)`
  - `convert_to_next_action(db, task_id, context_id, due_date)`
  - `convert_to_project(db, task_id, project_name)` - Create project from task
  - `mark_as_waiting(db, task_id, waiting_for)`
  - `mark_as_someday_maybe(db, task_id)`
  - `delete_task(db, task_id)` - For non-actionable items

### 3.3 Clarify Schemas
- [ ] Create schemas in `app/schemas/`
  - `ProjectCreate`, `ProjectResponse`
  - `ContextCreate`, `ContextResponse`
  - `TaskClarify` - Clarification data
  - `TaskUpdate` - Update task fields

### 3.4 Clarify API Endpoints
- [ ] Create `app/api/routers/clarify.py`
  - PUT `/api/gtd/tasks/{task_id}/clarify` - Clarify an inbox item
  - POST `/api/gtd/projects` - Create new project
  - POST `/api/gtd/contexts` - Create new context
  - GET `/api/gtd/projects` - List all projects
  - GET `/api/gtd/contexts` - List all contexts

### 3.5 Testing
- [ ] Unit tests for clarify_service
  - Test task clarification logic
  - Test conversion to next action
  - Test project creation from task
- [ ] Integration tests for clarify endpoints
  - Test clarify workflow
  - Test project/context creation
- [ ] E2E test: Capture → Clarify workflow

**Deliverables:**
- ✅ Working Clarify API with Projects and Contexts
- ✅ Task clarification logic implemented
- ✅ >90% test coverage

---

## Phase 4: GTD Phase 3 - Organize (Week 5)

### 4.1 Organize Service Layer
- [ ] Create `app/services/organize_service.py`
  - `get_next_actions(db, user_id, context_id=None)` - Filter by context
  - `get_projects(db, user_id, include_tasks=True)` - Projects with tasks
  - `get_waiting_for(db, user_id)` - All waiting items
  - `get_someday_maybe(db, user_id)` - Someday/maybe list
  - `assign_task_to_project(db, task_id, project_id)`
  - `assign_task_to_context(db, task_id, context_id)`

### 4.2 Organize API Endpoints
- [ ] Create `app/api/routers/organize.py`
  - GET `/api/gtd/next-actions` - Get all next actions (filterable by context)
  - GET `/api/gtd/projects/{project_id}/tasks` - Get tasks for a project
  - GET `/api/gtd/waiting-for` - Get waiting items
  - GET `/api/gtd/someday-maybe` - Get someday/maybe items
  - PUT `/api/gtd/tasks/{task_id}/project` - Assign task to project
  - PUT `/api/gtd/tasks/{task_id}/context` - Assign task to context

### 4.3 Advanced Filtering & Sorting
- [ ] Add query parameters for filtering
  - Filter by context, project, priority, due_date
  - Sort by created_at, due_date, priority
  - Pagination support (offset, limit)

### 4.4 Testing
- [ ] Unit tests for organize_service
  - Test filtering by context
  - Test project task retrieval
  - Test task assignment
- [ ] Integration tests
  - Test all organize endpoints
  - Test filtering and sorting
- [ ] E2E test: Full Capture → Clarify → Organize flow

**Deliverables:**
- ✅ Complete Organize API with filtering
- ✅ List views for all GTD categories
- ✅ >90% test coverage

---

## Phase 5: GTD Phase 4 - Engage (Week 6)

### 5.1 Engage Service Layer
- [ ] Create `app/services/engage_service.py`
  - `complete_task(db, task_id)` - Mark task as completed
  - `uncomplete_task(db, task_id)` - Revert completion
  - `get_available_tasks(db, user_id, context_id=None, energy_level=None)`
  - `get_task_by_id(db, task_id, user_id)` - Retrieve single task
  - `update_task(db, task_id, updates)` - Update task details

### 5.2 Task Completion Logic
- [ ] Add completed_at timestamp to Task model
- [ ] Create migration for new field
- [ ] Implement completion/uncompletion logic
  - Set status to COMPLETED
  - Set completed_at timestamp
  - Business rule: Can't edit completed tasks (except uncomplete)

### 5.3 Engage API Endpoints
- [ ] Create `app/api/routers/engage.py`
  - PUT `/api/gtd/tasks/{task_id}/complete` - Mark task complete
  - PUT `/api/gtd/tasks/{task_id}/uncomplete` - Mark task incomplete
  - GET `/api/gtd/tasks/{task_id}` - Get single task details
  - PUT `/api/gtd/tasks/{task_id}` - Update task
  - DELETE `/api/gtd/tasks/{task_id}` - Delete task

### 5.4 Testing
- [ ] Unit tests for engage_service
  - Test task completion
  - Test task update logic
- [ ] Integration tests
  - Test completion endpoints
  - Test task retrieval and update
- [ ] E2E test: Complete workflow from capture to completion

**Deliverables:**
- ✅ Task completion functionality
- ✅ Task CRUD operations
- ✅ >90% test coverage

---

## Phase 6: GTD Phase 5 - Review (Week 7)

### 6.1 Review Models
- [ ] Create Review model (`app/models/review.py`)
  - Fields: id, user_id, review_type (DAILY, WEEKLY), completed_at
  - Fields: notes, next_review_date
  - Foreign key to User

### 6.2 Review Service Layer
- [ ] Create `app/services/review_service.py`
  - `get_review_summary(db, user_id)` - Stats for review
    - Total tasks, completed tasks, inbox count
    - Next actions count, waiting count, projects count
  - `create_review(db, user_id, review_type, notes)`
  - `get_review_history(db, user_id, limit=10)`
  - `get_next_review_date(db, user_id)` - Calculate next review

### 6.3 Review Schemas
- [ ] Create review schemas
  - `ReviewCreate`, `ReviewResponse`
  - `ReviewSummary` - Stats for review dashboard

### 6.4 Review API Endpoints
- [ ] Create `app/api/routers/review.py`
  - GET `/api/gtd/review/summary` - Get review summary
  - POST `/api/gtd/review/complete` - Mark review as complete
  - GET `/api/gtd/review/history` - Get past reviews

### 6.5 Testing
- [ ] Unit tests for review_service
  - Test summary calculation
  - Test review creation
- [ ] Integration tests for review endpoints
- [ ] E2E test: Full GTD cycle with review

**Deliverables:**
- ✅ Review system implemented
- ✅ Review summary and history
- ✅ >90% test coverage

---

## Phase 7: Polish & Production Prep (Week 8)

### 7.1 API Documentation
- [ ] Enhance OpenAPI documentation
  - Add detailed descriptions to all endpoints
  - Add request/response examples
  - Document authentication requirements
  - Add tags for better organization

### 7.2 Error Handling & Validation
- [ ] Standardize error responses
  - Create custom exception classes
  - Consistent error format (code, message, details)
  - Proper HTTP status codes
- [ ] Add comprehensive input validation
  - Validate all user inputs via Pydantic
  - Add business rule validation in services
  - Add custom validators where needed

### 7.3 Performance Optimization
- [ ] Add database indexes
  - Review slow queries
  - Add composite indexes where needed
  - Analyze query plans
- [ ] Implement query optimization
  - Use eager loading for relationships
  - Avoid N+1 query problems
  - Add pagination to all list endpoints

### 7.4 Security Hardening
- [ ] Security audit
  - Review authentication implementation
  - Check for SQL injection vulnerabilities
  - Validate CORS configuration
  - Review secrets management
- [ ] Add rate limiting (optional for MVP)
- [ ] Add request validation middleware

### 7.5 Deployment Preparation
- [ ] Create production Dockerfile
  - Multi-stage build for smaller image
  - Security best practices
- [ ] Create docker-compose for production
  - PostgreSQL service
  - FastAPI service
  - Environment configuration
- [ ] Create deployment documentation
  - Environment variables guide
  - Database migration process
  - Backup and recovery procedures

### 7.6 Final Testing
- [ ] Load testing (optional)
  - Test performance under load
  - Identify bottlenecks
- [ ] Security testing
  - Run bandit security scan
  - Check for known vulnerabilities
- [ ] Full E2E test suite
  - Test all GTD workflows
  - Test error scenarios
  - Test edge cases

**Deliverables:**
- ✅ Production-ready API
- ✅ Complete documentation
- ✅ Deployment scripts and docs
- ✅ All tests passing with >90% coverage

---

## Phase 8: Optional Enhancements (Week 9-10)

### 8.1 Google OAuth2 Integration
- [ ] Setup Google OAuth2 credentials
- [ ] Implement OAuth2 flow
  - Authorization endpoint
  - Token exchange
  - User info retrieval
- [ ] Integrate with existing auth system
- [ ] Update authentication endpoints

### 8.2 Advanced Features
- [ ] Recurring tasks
  - Add recurrence fields to Task model
  - Implement recurrence logic
  - Auto-create recurring tasks
- [ ] Task dependencies
  - Add dependency relationships
  - Block tasks with incomplete dependencies
- [ ] File attachments
  - Add attachment model
  - Implement file upload
  - Store files securely
- [ ] Task notes and comments
  - Add notes model
  - Implement CRUD for notes
  - Associate notes with tasks

### 8.3 Search & Advanced Filtering
- [ ] Full-text search
  - Add search indexes
  - Implement search endpoint
  - Search across tasks, projects, contexts
- [ ] Saved filters
  - Allow users to save custom filters
  - Quick access to saved views

### 8.4 Analytics & Insights
- [ ] Productivity metrics
  - Tasks completed per day/week
  - Average time in inbox
  - Completion rate by context/project
- [ ] Analytics endpoints
  - GET `/api/analytics/productivity`
  - GET `/api/analytics/trends`

**Deliverables:**
- ✅ Enhanced functionality beyond MVP
- ✅ Improved user experience
- ✅ Analytics capabilities

---

## Success Metrics

### Technical Metrics
- [ ] API response time <200ms for 95% of requests
- [ ] Test coverage >90% across all modules
- [ ] Zero critical security vulnerabilities
- [ ] All type checks passing (mypy)
- [ ] All linting checks passing (ruff)

### Functional Metrics
- [ ] All 5 GTD phases fully implemented
- [ ] Complete CRUD for all entities
- [ ] Authentication and authorization working
- [ ] Database migrations working reliably

### Documentation Metrics
- [ ] README complete with setup instructions
- [ ] API documentation complete (OpenAPI)
- [ ] All public APIs have docstrings
- [ ] Deployment guide complete

---

## Risk Management

### Technical Risks
1. **Database migration issues**
   - Mitigation: Test migrations thoroughly, maintain rollback scripts
2. **Performance bottlenecks**
   - Mitigation: Early performance testing, proper indexing
3. **Authentication vulnerabilities**
   - Mitigation: Use proven libraries, security audit

### Timeline Risks
1. **Scope creep**
   - Mitigation: Stick to MVP scope, defer enhancements to Phase 8
2. **Underestimated complexity**
   - Mitigation: Build buffer time, prioritize core features

---

## Next Steps

1. Review and approve this roadmap
2. Set up development environment (Phase 0)
3. Begin Phase 1 implementation
4. Weekly progress reviews
5. Adjust timeline based on actual progress

---

**Last Updated:** 2025-11-16
**Version:** 1.0
**Status:** Planning
