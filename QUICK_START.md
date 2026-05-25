# 🚀 Quick Start - Copy & Paste Commands

## 📋 Prerequisites

Ensure you have the following installed:
- **Python 3.12+** - [Download](https://www.python.org/downloads/)
- **Docker & Docker Compose** - [Install Guide](https://docs.docker.com/get-docker/)
- **Git** - [Download](https://git-scm.com/)
- **PostgreSQL** (for local development) or use Docker
- **Redis** (for background tasks) or use Docker

## 🗂️ Project Setup

```bash
# Clone and navigate to project
git clone <repository-url>
cd codebase_fastapi_v2

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
uv sync --dev
```

## ⚙️ Environment Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit environment variables
nano .env  # or use your preferred editor
```

Required environment variables:
```env
DATABASE_URL=postgresql://user:password@localhost:5432/dbname
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

## 🚀 Implementation Steps

### Step 1: Create Constitution
```bash
/speckit.constitution Focus on clean architecture, comprehensive testing, API documentation, production readiness, and following FastAPI best practices. Include principles for dependency injection, error handling, logging, and security.
```

### Step 2: Create Specification
```bash
/speckit.specify Build a modern FastAPI boilerplate template that includes:
- User authentication and authorization system with JWT
- CRUD operations with pagination and filtering
- Database integration with SQLAlchemy and Alembic migrations
- Comprehensive API documentation with OpenAPI/Swagger
- Production-ready Docker configuration
- Complete testing suite with pytest
- Background task processing with Celery
- Redis caching layer
- Security best practices (CORS, rate limiting, input validation)
- Logging and monitoring setup
- CI/CD pipeline with GitHub Actions
- Environment-based configuration management
```

### Step 3: Create Technical Plan
```bash
/speckit.plan Technology Stack:
- Backend: FastAPI with Python 3.12+
- Database: PostgreSQL with SQLAlchemy ORM
- Migrations: Alembic
- Authentication: JWT with passlib
- Background Tasks: Celery with Redis
- Testing: pytest with factory-boy
- Documentation: OpenAPI/Swagger auto-generated
- Containerization: Docker with docker-compose
- Code Quality: Black, Flake8, mypy
- CI/CD: GitHub Actions
- Package Management: Poetry/UV

Architecture Pattern: Clean Architecture with dependency injection
- api/ layer for HTTP endpoints
- services/ layer for business logic
- repositories/ layer for data access
- models/ layer for database entities
- schemas/ layer for Pydantic models
- core/ layer for configuration and utilities
```

### Step 4: Generate Tasks
```bash
/speckit.tasks
```

### Step 5: Test Application

```bash
# Test health endpoint
curl http://localhost:8000/health

# Test API documentation
curl http://localhost:8000/docs

# Run tests
uv run pytest

# Run with coverage
uv run pytest --cov=src/ --cov-report=html
```

## ✅ Verification Checklist

- [ ] Application starts without errors
- [ ] Health endpoint returns 200 OK
- [ ] API documentation loads correctly
- [ ] Database connection works
- [ ] Redis connection works
- [ ] All tests pass
- [ ] Pre-commit hooks pass
- [ ] Docker containers run successfully

## ✅ Verification Steps

After implementation, verify everything works:

### 1. Database Setup
```bash
# Start PostgreSQL and Redis (if using Docker)
docker-compose up -d postgres redis

# Run database migrations
alembic upgrade head

# Create admin user
python scripts/create_admin.py
```

### 2. Start Application
```bash
# Start FastAPI server
uvicorn src.app.main:app --reload --host 0.0.0.0 --port 8000

# Start Celery worker (another terminal)
celery -A src.app.core.celery worker --loglevel=info
```

### 3. Test Endpoints
```bash
# Health check
curl http://localhost:8000/health

# API documentation
open http://localhost:8000/docs

# Authentication test
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin@example.com", "password": "admin"}'
```

### 4. Run Tests
```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=src/app --cov-report=html

# Run specific test
uv run pytest tests/test_auth.py -v
```

## 🐳 Docker Deployment

```bash
# Build and run all services
docker-compose up -d

# View logs
docker-compose logs -f app

# Stop services
docker-compose down
```

## 🔧 Common Issues & Troubleshooting

### Database Connection Issues
```bash
# Check PostgreSQL status
docker-compose ps postgres

# Reset database
docker-compose down -v
docker-compose up -d postgres
alembic upgrade head
```

### Redis Connection Issues
```bash
# Check Redis status
docker-compose ps redis

# Test Redis connection
redis-cli ping
```

### Import Errors
```bash
# Reinstall dependencies
uv sync --dev

# Check Python path
uv run python -c "import sys; print(sys.path)"
```

### Permission Issues
```bash
# Fix file permissions
chmod +x scripts/*.py

# Fix Docker permissions
sudo chown -R $USER:$USER .
```

## 🎉 Success!

If all verification steps pass, you have successfully:
- ✅ Set up FastAPI project with clean architecture
- ✅ Configured authentication system
- ✅ Established database with migrations
- ✅ Created API endpoints with documentation
- ✅ Set up testing framework
- ✅ Configured Docker deployment
- ✅ Implemented CI/CD pipeline

## 📚 Next Steps

1. **Customize models** - Add your business logic models
2. **Extend API endpoints** - Add your specific endpoints
3. **Configure monitoring** - Set up logging and metrics
4. **Deploy to staging** - Test in staging environment
5. **Deploy to production** - Go live!

For detailed development guidelines, see **[DEVELOPMENT.md](DEVELOPMENT.md)**.
