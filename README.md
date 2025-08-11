# ToDo Portal - Multi-Tenant Todo Application

A modern, multi-tenant todo application built with FastAPI, featuring role-based access control (RBAC), OpenTelemetry observability, and SQLite database with Alembic migrations.

## 🚀 Features

- **Multi-tenant Architecture**: Secure tenant isolation using `x-tenant-id` headers
- **CRUD Operations**: Create, read, update, delete todos with filtering and pagination
- **Role-Based Access Control (RBAC)**: Configurable permissions and role management
- **OpenTelemetry Integration**: Distributed tracing and custom metrics
- **Database Management**: SQLite with Alembic migrations for schema versioning
- **Async Support**: Full async/await support for database operations
- **Comprehensive Testing**: 28+ test cases covering API, repository, and middleware layers
- **Docker Ready**: Containerized deployment with health checks

## 📋 Prerequisites

- **Python 3.11+**
- **Virtual Environment** (recommended)
- **Docker** (optional, for containerized deployment)

## 🛠️ Installation & Setup

### 1. Clone and Navigate
```bash
git clone <repository-url>
cd todo-portal
```

### 2. Create Virtual Environment
```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Database Setup
```bash
# Run database migrations
python -m alembic upgrade head
```

## 🚀 Running the Application

### Option 1: Using the Server Script
```bash
python server.py
```

### Option 2: Using Uvicorn Directly
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Option 3: Using Docker
```bash
# Build the image
docker build -t todo-portal .

# Run the container
docker run -p 8000:8000 todo-portal
```

The application will be available at: **http://localhost:8000**

## 📖 API Usage

### Health Check
```bash
curl http://localhost:8000/
# Response: "ToDo Portal Running..."
```

### Authentication Headers
All API requests require these headers:
```bash
-H "x-tenant-id: your-tenant-id"
-H "email: user@example.com"
-H "x-user-role: USER"  # Optional, defaults to USER
```

### Todo Operations

#### Create a Todo
```bash
curl -X POST http://localhost:8000/api/todos \
  -H "Content-Type: application/json" \
  -H "x-tenant-id: tenant-123" \
  -H "email: user@example.com" \
  -d '{
    "title": "Complete project documentation",
    "description": "Update README and API docs",
    "completed": false
  }'
```

#### List Todos (with pagination & filtering)
```bash
# Basic list
curl http://localhost:8000/api/todos \
  -H "x-tenant-id: tenant-123" \
  -H "email: user@example.com"

# With pagination
curl "http://localhost:8000/api/todos?page=0&size=10" \
  -H "x-tenant-id: tenant-123" \
  -H "email: user@example.com"

# With filters
curl "http://localhost:8000/api/todos?completed=false&title=project" \
  -H "x-tenant-id: tenant-123" \
  -H "email: user@example.com"
```

#### Get Specific Todo
```bash
curl http://localhost:8000/api/todos/1 \
  -H "x-tenant-id: tenant-123" \
  -H "email: user@example.com"
```

#### Update Todo
```bash
curl -X PUT http://localhost:8000/api/todos/1 \
  -H "Content-Type: application/json" \
  -H "x-tenant-id: tenant-123" \
  -H "email: user@example.com" \
  -d '{
    "title": "Updated title",
    "completed": true
  }'
```

#### Toggle Todo Completion
```bash
curl -X PATCH http://localhost:8000/api/todos/1/toggle \
  -H "x-tenant-id: tenant-123" \
  -H "email: user@example.com"
```

#### Delete Todo
```bash
curl -X DELETE http://localhost:8000/api/todos/1 \
  -H "x-tenant-id: tenant-123" \
  -H "email: user@example.com"
```

#### Get Todo Statistics
```bash
curl http://localhost:8000/api/todos/stats/summary \
  -H "x-tenant-id: tenant-123" \
  -H "email: user@example.com"
```

## 🧪 Testing

### Run All Tests
```bash
./run_unit_test.sh
```

### Run Specific Test Categories
```bash
# API tests
python -m pytest tests/test_todo_api.py -v

# Repository tests  
python -m pytest tests/test_todo_repository.py -v

# Middleware tests
python -m pytest tests/test_main.py -v

# Server tests
python -m pytest tests/test_server.py -v
```

### Test Coverage
```bash
# Generate coverage report
python -m pytest --cov=src --cov-report=html
# Open htmlcov/index.html in browser
```

## 🗄️ Database Management

### Run Migrations
```bash
# Apply all pending migrations
python -m alembic upgrade head

# Apply specific migration
python -m alembic upgrade <revision_id>
```

### Create New Migration
```bash
# Auto-generate migration from model changes
python -m alembic revision --autogenerate -m "Description of changes"

# Create blank migration
python -m alembic revision -m "Description of changes"
```

### Migration History
```bash
# View migration history
python -m alembic history

# View current revision
python -m alembic current
```

### Rollback Migrations
```bash
# Rollback to previous migration
python -m alembic downgrade -1

# Rollback to specific revision
python -m alembic downgrade <revision_id>
```

## ⚙️ Configuration

### Environment Variables
```bash
export CONFIG_PATH="conf"
export EXT_CONFIG_PATH="conf"
```

### Configuration Files
- `conf/default_config.yaml` - Database and application settings
- `conf/default-config.properties` - Server and RBAC settings
- `conf/role_based_endpoint_permission_mapping.json` - RBAC permissions

### Key Configuration Options

#### Database Configuration (`conf/default_config.yaml`)
```yaml
database:
  url: "sqlite+aiosqlite:///database.db"
```

#### Server Configuration (`conf/default-config.properties`)
```properties
server.host=0.0.0.0
server.port=8000
server.uvicorn.workers=1

# RBAC Settings
rbac_enabled=False
default_roles=OWNER
```

## 🏗️ Development

### Project Structure
```
todo-portal/
├── src/
│   ├── database/          # Database connection and models
│   ├── models/            # SQLAlchemy ORM models
│   ├── todo/              # Todo business logic
│   │   ├── controller.py  # Business logic layer
│   │   ├── repository.py  # Data access layer
│   │   ├── routes.py      # API routes
│   │   └── schemas.py     # Pydantic models
│   ├── app_utils.py       # Application utilities
│   ├── logging_config.py  # Logging configuration
│   └── otel_utils.py      # OpenTelemetry setup
├── tests/                 # Test suite
├── alembic/              # Database migrations
├── conf/                 # Configuration files
├── docker/               # Docker configuration
└── scripts/              # Deployment scripts
```

### Adding New Features
1. **Models**: Add SQLAlchemy models in `src/models/`
2. **Repository**: Create data access methods in `src/todo/repository.py`
3. **Controller**: Add business logic in `src/todo/controller.py`
4. **Routes**: Define API endpoints in `src/todo/routes.py`
5. **Schemas**: Define Pydantic models in `src/todo/schemas.py`
6. **Tests**: Add test cases in `tests/`
7. **Migration**: Generate Alembic migration for schema changes

### Code Quality
```bash
# Run linting (if configured)
flake8 src/

# Format code (if black is installed)
black src/

# Type checking (if mypy is installed)
mypy src/
```

## 🐳 Docker Deployment

### Build Image
```bash
docker build -t todo-portal:latest .
```

### Run Container
```bash
# Basic run
docker run -p 8000:8000 todo-portal:latest

# With environment variables
docker run -p 8000:8000 \
  -e CONFIG_PATH="/app/conf" \
  -v $(pwd)/database.db:/app/database.db \
  todo-portal:latest

# With custom configuration
docker run -p 8000:8000 \
  -v $(pwd)/conf:/app/conf \
  -v $(pwd)/database.db:/app/database.db \
  todo-portal:latest
```

### Docker Compose (if available)
```bash
docker-compose up -d
```

## 📊 Monitoring & Observability

The application includes OpenTelemetry integration for:
- **Distributed Tracing**: Track requests across services
- **Custom Metrics**: Monitor todo operations and performance
- **Logging**: Structured logging with correlation IDs

### Health Checks
- **Application**: `GET /` or `GET /api/healthcheck/status`
- **Database**: Automatic health checks in Docker container

## 🔧 Troubleshooting

### Common Issues

#### Database Connection Issues
```bash
# Check if database file exists
ls -la database.db

# Verify database schema
python -m alembic current

# Reset database (caution: loses data)
rm database.db
python -m alembic upgrade head
```

#### Import Errors
```bash
# Ensure virtual environment is activated
source .venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

#### Port Already in Use
```bash
# Find process using port 8000
lsof -i :8000

# Kill process (replace PID)
kill -9 <PID>

# Or use different port
uvicorn main:app --port 8001
```

## 📚 Additional Documentation

- [Database Development Guide](DATABASE_DEVELOPMENT.md)
- [Database Architecture](README_DATABASE.md)
- [Quick Database Reference](QUICK_DB_REFERENCE.md)

## 🤝 Contributing

1. Create a feature branch
2. Make your changes
3. Add tests for new functionality
4. Ensure all tests pass: `./run_unit_test.sh`
5. Submit a pull request

## 📄 License

[Add your license information here]

---

## 📞 Support

For issues and questions:
- Create an issue in the repository
- Check the troubleshooting section above
- Review the additional documentation files

**Happy Todo Management!** 🎉
