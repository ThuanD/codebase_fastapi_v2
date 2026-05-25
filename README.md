# FastAPI Boilerplate Template

A modern, production-ready FastAPI boilerplate template built with clean architecture and comprehensive tooling.

## Quick Start

### Prerequisites
- Python 3.13+
- Docker & Docker Compose
- PostgreSQL 15+
- Redis 7+

### Setup in 5 Minutes

```bash
# 1. Clone and setup
git clone <repository-url>
cd codebase_fastapi_v2
cp .env.example .env

# 2. Start services
docker compose up -d postgres redis

# 3. Setup database
uv run alembic upgrade head

# 4. Run application
uv run uvicorn src.app.main:app --reload

# 5. Access API
# Health check: http://localhost:8000/api/v1/health/live
# Documentation: http://localhost:8000/docs
```

## Architecture

Clean Architecture with dependency injection:

```
+-------------------+
|   API Layer       | <- HTTP endpoints, request/response
+-------------------+
| Service Layer     | <- Business logic, use cases
+-------------------+
| Repository Layer  | <- Data access, database operations
+-------------------+
|   Model Layer     | <- Database entities, ORM models
+-------------------+
|  Schema Layer     | <- Pydantic models, validation
+-------------------+
|   Core Layer      | <- Configuration, utilities, security
+-------------------+
```

## Technology Stack

- **Backend**: FastAPI with Python 3.13+
- **Database**: PostgreSQL with async SQLAlchemy (asyncpg)
- **Migrations**: Alembic
- **Authentication**: JWT with passlib
- **Background Tasks**: Celery with Redis
- **Testing**: pytest with factory-boy
- **Documentation**: OpenAPI/Swagger auto-generated
- **Containerization**: Docker with docker compose
- **Code Quality**: Ruff, mypy, pre-commit hooks
- **CI/CD**: GitHub Actions
- **Package Management**: UV

## Features

- Clean Architecture with dependency injection
- JWT Authentication with role-based authorization
- Database Integration with PostgreSQL and Alembic migrations
- API Documentation with OpenAPI/Swagger
- Production Ready Docker configuration
- Comprehensive Testing with pytest
- Background Tasks with Celery
- Redis Caching layer
- Security Best Practices (CORS, rate limiting, validation)
- Structured Logging with correlation IDs
- CI/CD Pipeline with GitHub Actions
- Environment Configuration management

## Development

### Code Quality
```bash
# Install pre-commit hooks
uv tool run pre-commit install

# Run quality checks
uv run ruff check src/ tests/
uv run ruff format src/ tests/
uv run mypy -p src.app
```

### Testing
```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=src/ --cov-report=html
```

### Database Migrations
```bash
# Create migration
uv run alembic revision --autogenerate -m "Add new feature"

# Apply migrations
uv run alembic upgrade head
```

## Documentation

- [API Documentation](http://localhost:8000/docs) - Interactive OpenAPI docs
- [Development Guide](docs/development.md) - Detailed development setup
- [API Reference](docs/api.md) - Complete API documentation

## Docker Deployment

### Prerequisites
- Docker & Docker Compose installed
- `.env` file configured (copy from `.env.docker` for Docker or `.env.example` for local)

### Development Setup
```bash
# 1. Copy Docker environment file
cp .env.docker .env

# 2. Update configuration in .env file
# Edit SECRET_KEY and other sensitive settings

# 3. Start development environment
docker compose -f docker/compose.yaml up -d

# 4. Check services status
docker compose -f docker/compose.yaml ps

# 5. View logs
docker compose -f docker/compose.yaml logs -f api
```

### Production Setup
```bash
# 1. Copy production environment file
cp .env.example .env.production

# 2. Update production configuration
# Set DEBUG=false, update SECRET_KEY, database credentials, etc.

# 3. Start production environment
docker compose -f docker/compose.production.yaml --env-file .env.production up -d

# 4. Monitor services
docker compose -f docker/compose.production.yaml --env-file .env.production ps
```

### Service URLs
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Flower (Celery Monitor)**: http://localhost:5555
- **Database**: localhost:5432
- **Redis**: localhost:6379

### Common Commands
```bash
# Stop all services
docker compose -f docker/compose.yaml down

# Stop and remove volumes
docker compose -f docker/compose.yaml down -v

# Rebuild and start
docker compose -f docker/compose.yaml up --build -d

# View logs for specific service
docker compose -f docker/compose.yaml logs -f api

# Execute commands in container
docker compose -f docker/compose.yaml exec api bash
```

## Project Status

- **Current Version**: 0.1.0
- **Phase**: Foundation Complete, User Stories In Progress
- **Test Coverage**: Target 80%

## Contributing

1. Ensure all pre-commit checks pass
2. Maintain test coverage above 80%
3. Submit pull requests with clear descriptions

## License

MIT License - see [LICENSE](LICENSE) file for details.
