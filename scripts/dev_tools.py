#!/usr/bin/env python3
"""
Development tools and utilities for FastAPI boilerplate.
"""

import argparse
import subprocess
import sys
from pathlib import Path


def run_command(command: str, check: bool = True) -> subprocess.CompletedProcess:
    """Run shell command and return result."""
    print(f"Running: {command}")
    result = subprocess.run(
        command,
        shell=True,
        capture_output=True,
        text=True,
        check=check,
    )
    return result


def setup_environment():
    """Setup development environment."""
    print("🚀 Setting up development environment...")

    # Create virtual environment if not exists
    if not Path(".venv").exists():
        print("Creating virtual environment...")
        run_command("python -m venv .venv")

    # Install dependencies
    print("Installing dependencies...")
    run_command(".venv/bin/pip install --upgrade pip")
    run_command(".venv/bin/pip install -r requirements.txt")

    # Install development dependencies
    run_command(".venv/bin/pip install -r requirements-dev.txt")

    # Setup pre-commit hooks
    print("Setting up pre-commit hooks...")
    run_command(".venv/bin/pre-commit install")

    print("✅ Development environment setup complete!")


def run_tests(test_type: str = "all", coverage: bool = True):
    """Run tests with different options."""
    print(f"🧪 Running {test_type} tests...")

    base_cmd = ".venv/bin/pytest"

    if test_type == "unit":
        base_cmd += " -m unit"
    elif test_type == "integration":
        base_cmd += " -m integration"
    elif test_type == "performance":
        base_cmd += " -m performance -s"
    elif test_type == "slow":
        base_cmd += " -m slow -s"

    if coverage:
        base_cmd += " --cov=src --cov-report=html --cov-report=term-missing"

    run_command(base_cmd, check=False)


def lint_code():
    """Run linting and formatting checks."""
    print("🔍 Running linting checks...")

    # Run ruff
    print("Running ruff...")
    run_command(".venv/bin/ruff check src/ tests/")

    # Run black
    print("Running black...")
    run_command(".venv/bin/black --check src/ tests/")

    # Run isort
    print("Running isort...")
    run_command(".venv/bin/isort --check-only src/ tests/")

    # Run mypy
    print("Running mypy...")
    run_command(".venv/bin/mypy src/", check=False)

    print("✅ Linting complete!")


def format_code():
    """Format code with black and isort."""
    print("🎨 Formatting code...")

    # Run black
    run_command(".venv/bin/black src/ tests/")

    # Run isort
    run_command(".venv/bin/isort src/ tests/")

    print("✅ Code formatted!")


def start_dev_server(host: str = "127.0.0.1", port: int = 8000, reload: bool = True):
    """Start development server."""
    print(f"🚀 Starting development server on {host}:{port}")

    cmd = f".venv/bin/uvicorn src.app.main:app --host {host} --port {port}"
    if reload:
        cmd += " --reload"

    # Run in foreground (don't capture output)
    subprocess.run(cmd, shell=True)


def start_docker():
    """Start Docker services."""
    print("🐳 Starting Docker services...")
    run_command("docker-compose -f docker/docker-compose.yml up -d")
    print("✅ Docker services started!")


def stop_docker():
    """Stop Docker services."""
    print("🛑 Stopping Docker services...")
    run_command("docker-compose -f docker/docker-compose.yml down")
    print("✅ Docker services stopped!")


def migrate_database():
    """Run database migrations."""
    print("🗄️ Running database migrations...")
    run_command(".venv/bin/alembic upgrade head")
    print("✅ Database migrations complete!")


def seed_database():
    """Seed database with initial data."""
    print("🌱 Seeding database...")
    run_command(".venv/bin/python scripts/seed_data.py")
    print("✅ Database seeded!")


def reset_database():
    """Reset database (drop and recreate)."""
    print("🗑️ Resetting database...")

    # Stop Docker services
    stop_docker()

    # Remove Docker volumes
    run_command("docker volume rm fastapi_boilerplate_postgres_data", check=False)

    # Start Docker services
    start_docker()

    # Wait for database to be ready
    import time

    time.sleep(5)

    # Run migrations
    migrate_database()

    # Seed database
    seed_database()

    print("✅ Database reset complete!")


def generate_docs():
    """Generate API documentation."""
    print("📚 Generating API documentation...")

    # Create docs directory if not exists
    Path("docs/api").mkdir(parents=True, exist_ok=True)

    # Generate OpenAPI JSON
    run_command(
        ".venv/bin/python -c "
        '"from src.app.main import app; '
        "import json; "
        "with open('docs/api/openapi.json', 'w') as f: "
        'json.dump(app.openapi(), f, indent=2)"'
    )

    print("✅ API documentation generated!")


def run_security_scan():
    """Run security vulnerability scan."""
    print("🔒 Running security scan...")

    # Run bandit
    print("Running bandit...")
    run_command(".venv/bin/bandit -r src/", check=False)

    # Run safety
    print("Running safety...")
    run_command(".venv/bin/safety check", check=False)

    print("✅ Security scan complete!")


def check_dependencies():
    """Check for outdated dependencies."""
    print("📦 Checking dependencies...")

    # Check for outdated packages
    run_command(".venv/bin/pip list --outdated", check=False)

    # Check for security vulnerabilities
    run_command(".venv/bin/safety check", check=False)

    print("✅ Dependency check complete!")


def backup_database():
    """Backup database."""
    print("💾 Backing up database...")

    import datetime

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = f"backups/db_backup_{timestamp}.sql"

    # Create backups directory
    Path("backups").mkdir(exist_ok=True)

    # Run backup command
    cmd = (
        f"docker exec fastapi_boilerplate_postgres_1 "
        f"pg_dump -U postgres fastapi_boilerplate > {backup_file}"
    )
    run_command(cmd, check=False)

    print(f"✅ Database backed up to {backup_file}")


def clean_project():
    """Clean project artifacts and caches."""
    print("🧹 Cleaning project...")

    # Remove Python cache files
    run_command("find . -type d -name __pycache__ -exec rm -rf {} +", check=False)
    run_command("find . -type f -name '*.pyc' -delete", check=False)

    # Remove coverage files
    run_command("rm -rf htmlcov/ .coverage", check=False)

    # Remove build artifacts
    run_command("rm -rf build/ dist/ *.egg-info/", check=False)

    # Remove Docker artifacts
    run_command("docker system prune -f", check=False)

    print("✅ Project cleaned!")


def show_project_info():
    """Show project information and status."""
    print("📊 Project Information:")
    print("=" * 50)

    # Git status
    print("\n🔧 Git Status:")
    run_command("git status --porcelain", check=False)

    # Python version
    print("\n🐍 Python Version:")
    run_command(".venv/bin/python --version")

    # Installed packages
    print("\n📦 Installed Packages:")
    run_command(".venv/bin/pip list | head -20", check=False)

    # Docker status
    print("\n🐳 Docker Status:")
    run_command("docker-compose -f docker/docker-compose.yml ps", check=False)

    print("\n✅ Project information displayed!")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(description="FastAPI Boilerplate Development Tools")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Setup commands
    subparsers.add_parser("setup", help="Setup development environment")

    # Test commands
    test_parser = subparsers.add_parser("test", help="Run tests")
    test_parser.add_argument(
        "--type",
        choices=["all", "unit", "integration", "performance", "slow"],
        default="all",
        help="Type of tests to run",
    )
    test_parser.add_argument("--no-coverage", action="store_true", help="Skip coverage")

    # Code quality commands
    subparsers.add_parser("lint", help="Run linting checks")
    subparsers.add_parser("format", help="Format code")
    subparsers.add_parser("security", help="Run security scan")

    # Server commands
    server_parser = subparsers.add_parser("serve", help="Start development server")
    server_parser.add_argument("--host", default="127.0.0.1", help="Host to bind to")
    server_parser.add_argument("--port", type=int, default=8000, help="Port to bind to")
    server_parser.add_argument("--no-reload", action="store_true", help="Disable auto-reload")

    # Docker commands
    subparsers.add_parser("docker-start", help="Start Docker services")
    subparsers.add_parser("docker-stop", help="Stop Docker services")

    # Database commands
    subparsers.add_parser("migrate", help="Run database migrations")
    subparsers.add_parser("seed", help="Seed database")
    subparsers.add_parser("reset-db", help="Reset database")
    subparsers.add_parser("backup", help="Backup database")

    # Utility commands
    subparsers.add_parser("docs", help="Generate documentation")
    subparsers.add_parser("deps", help="Check dependencies")
    subparsers.add_parser("clean", help="Clean project")
    subparsers.add_parser("info", help="Show project information")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    try:
        if args.command == "setup":
            setup_environment()
        elif args.command == "test":
            run_tests(args.type, not args.no_coverage)
        elif args.command == "lint":
            lint_code()
        elif args.command == "format":
            format_code()
        elif args.command == "security":
            run_security_scan()
        elif args.command == "serve":
            start_dev_server(args.host, args.port, not args.no_reload)
        elif args.command == "docker-start":
            start_docker()
        elif args.command == "docker-stop":
            stop_docker()
        elif args.command == "migrate":
            migrate_database()
        elif args.command == "seed":
            seed_database()
        elif args.command == "reset-db":
            reset_database()
        elif args.command == "backup":
            backup_database()
        elif args.command == "docs":
            generate_docs()
        elif args.command == "deps":
            check_dependencies()
        elif args.command == "clean":
            clean_project()
        elif args.command == "info":
            show_project_info()
        else:
            parser.print_help()
    except KeyboardInterrupt:
        print("\n❌ Operation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
