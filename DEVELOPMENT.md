# 📚 Development Guide

This guide covers development setup, coding standards, testing procedures, and contribution guidelines for the FastAPI v2 project.

## 🛠️ Development Environment Setup

### Local Development

```bash
# 1. Clone repository
git clone <repository-url>
cd codebase_fastapi_v2

# 2. UV environment (recommended)
uv sync --dev

# 3. Setup pre-commit hooks
pre-commit install

# 4. Environment setup
cp .env.example .env
# Edit .env with your local configuration
```

### Docker Development

```bash
# Start development environment
docker-compose -f docker-compose.dev.yml up -d

# View logs
docker-compose logs -f app

# Stop services
docker-compose down
```

## 🏗️ Project Architecture

### Layer Structure

```
src/app/
├── api/          # HTTP endpoints, request/response handling
├── services/     # Business logic, use cases
├── repositories/  # Data access, database operations
├── models/       # Database entities, ORM models
├── schemas/      # Pydantic models, validation
├── core/         # Configuration, utilities, security
└── middleware/   # Custom middleware
```

### Key Principles

1. **Dependency Injection**: Use FastAPI's DI system
2. **Separation of Concerns**: Each layer has specific responsibilities
3. **Type Safety**: Use Python type hints throughout
4. **Error Handling**: Consistent error responses
5. **Validation**: Pydantic schemas for input validation

## 📝 Coding Standards

### Code Style

We use automated tools to maintain code quality:

```bash
# Format and lint code (using uvx ruff)
uvx ruff format src/ tests/
uvx ruff check src/ tests/

# Type checking
uv run mypy src/

# Security check
uv run bandit -r src/
```

### Naming Conventions

- **Files**: `snake_case.py`
- **Classes**: `PascalCase`
- **Functions/Variables**: `snake_case`
- **Constants**: `UPPER_SNAKE_CASE`
- **Private**: `_leading_underscore`

### Documentation

```python
def example_function(param1: str, param2: int) -> bool:
    """
    Brief description of the function.

    Args:
        param1: Description of param1
        param2: Description of param2

    Returns:
        Description of return value

    Raises:
        ValueError: When param1 is invalid
    """
    pass
```

## 🧪 Testing Guidelines

### Test Structure

```
tests/
├── conftest.py          # pytest configuration and fixtures
├── test_auth.py         # Authentication tests
├── test_users.py        # User management tests
├── test_health.py       # Health check tests
└── integration/         # Integration tests
    ├── test_api.py
    └── test_database.py
```

### Writing Tests

```python
import pytest
from fastapi.testclient import TestClient
from src.app.main import app

@pytest.fixture
def client():
    return TestClient(app)

def test_create_user(client):
    response = client.post(
        "/api/v1/users/",
        json={"email": "test@example.com", "password": "password123"}
    )
    assert response.status_code == 201
    assert response.json()["email"] == "test@example.com"
```

### Running Tests

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=src/app --cov-report=html

# Run specific test file
uv run pytest tests/test_auth.py

# Run with verbose output
uv run pytest -v

# Run only failed tests
uv run pytest --lf
```

### Test Categories

1. **Unit Tests**: Test individual functions/classes
2. **Integration Tests**: Test component interactions
3. **API Tests**: Test HTTP endpoints
4. **Database Tests**: Test database operations

## 🔄 Development Workflow

### 1. Feature Development

```bash
# Create feature branch
git checkout -b feature/new-feature

# Make changes...
# Follow coding standards
# Write tests

# Run quality checks
pre-commit run --all-files
pytest
```

### 2. Using Spec Kit

For new features, use Spec Kit workflows:

```bash
# Update specification
/speckit.specify Add new feature for user profile management

# Generate tasks
/speckit.tasks

# Implement
/speckit.implement
```

### 3. Code Review Process

1. **Self-Review**: Ensure code passes all checks
2. **Create PR**: With clear description and testing steps
3. **Review**: Address feedback from maintainers
4. **Merge**: After approval and CI passes

## 📊 Database Development

### Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "Description of changes"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1

# View migration history
alembic history

# View current revision
alembic current
```

### Database Seeding

```bash
# Create admin user
python scripts/create_admin.py

# Seed test data
python scripts/seed_data.py
```

## 🔒 Security Guidelines

### Authentication & Authorization

- Use JWT tokens for authentication
- Implement role-based access control
- Validate all inputs using Pydantic schemas
- Use HTTPS in production

### Sensitive Data

- Never commit secrets or API keys
- Use environment variables for configuration
- Implement proper logging without sensitive data
- Follow OWASP security guidelines

## 📈 Performance Guidelines

### Database Optimization

- Use database indexes appropriately
- Implement pagination for large datasets
- Use connection pooling
- Monitor query performance

### Caching Strategy

- Cache frequently accessed data
- Use Redis for session storage
- Implement cache invalidation
- Monitor cache hit rates

### API Performance

- Use async/await for I/O operations
- Implement rate limiting
- Optimize response sizes
- Use compression for large responses

## 🚀 Deployment Guidelines

### Environment Variables

Required for production:
```env
DATABASE_URL=postgresql://...
REDIS_URL=redis://...
SECRET_KEY=your-production-secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
ENVIRONMENT=production
LOG_LEVEL=INFO
```

### Docker Deployment

```bash
# Build production image
docker build -f Dockerfile.prod -t fastapi-app .

# Run with docker-compose
docker-compose -f docker-compose.prod.yml up -d
```

### Health Checks

- Implement `/health` endpoint
- Monitor database connectivity
- Check external service dependencies
- Set up proper logging and monitoring

## 🤝 Contributing Guidelines

### Before Contributing

1. Read the project constitution
2. Understand the architecture
3. Set up development environment
4. Review existing code and tests

### Making Changes

1. **Small, focused commits**: Each commit should do one thing
2. **Clear commit messages**: Use conventional commit format
3. **Test coverage**: Ensure new code is tested
4. **Documentation**: Update relevant docs

### Commit Message Format

```
type(scope): description

feat(auth): add JWT token refresh
fix(database): resolve connection pool issue
docs(api): update authentication documentation
```

### Pull Request Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
```

## 🔍 Debugging Guidelines

### Common Issues

1. **Import Errors**: Check Python path and virtual environment
2. **Database Issues**: Verify connection string and migrations
3. **Authentication**: Check token configuration and headers
4. **Performance**: Monitor logs and database queries

### Debugging Tools

```bash
# Check application logs
docker-compose logs -f app

# Database connection test
python scripts/test_db.py

# Redis connection test
python scripts/test_redis.py

# Profile application
python -m cProfile -o profile.stats src/app/main.py
```

## 📋 Code Quality Checklist

Before submitting code, ensure:

- [ ] Code follows style guidelines (black, flake8)
- [ ] Type hints are correct (mypy passes)
- [ ] Tests pass (pytest)
- [ ] Documentation is updated
- [ ] Security best practices followed
- [ ] Performance considerations addressed
- [ ] Error handling is appropriate
- [ ] Logging is implemented where needed

## 🆘 Getting Help

1. **Documentation**: Check existing docs first
2. **Issues**: Search GitHub issues before creating new ones
3. **Discussions**: Use GitHub Discussions for questions
4. **Spec Kit**: Use `/speckit.clarify` for project-specific questions

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Pydantic Documentation](https://pydantic-docs.helpmanual.io/)
- [Pytest Documentation](https://docs.pytest.org/)
- [Docker Documentation](https://docs.docker.com/)

---

For project-specific questions, use Spec Kit workflows or refer to the project constitution.
