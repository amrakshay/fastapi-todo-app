# Database Layer Documentation

This todo application uses **SQLAlchemy** with **async support** and **Alembic migrations** for database management.

## 📁 Database Structure

```
src/
├── database/
│   ├── __init__.py        # Database module
│   ├── base.py           # BaseModel with multi-tenant support
│   ├── connection.py     # Async engine management
│   └── session.py        # Session factory and manager
├── models/
│   ├── __init__.py       # Model imports
│   └── todo.py          # Todo model
alembic/
├── versions/             # Migration files
├── env.py               # Alembic configuration
└── script.py.mako       # Migration template
```

## 🏗️ Architecture Features

### ✅ **Multi-Tenant Support**
- All models inherit from `BaseModel` with automatic `tenant_id` field
- Indexed `tenant_id` for performance
- Data isolation by tenant

### ✅ **Async Database Operations**
- SQLAlchemy async engine with aiosqlite
- Async session management
- Non-blocking database operations

### ✅ **Migration Management**
- Alembic for schema versioning
- Auto-generation from model changes
- Rollback capabilities

### ✅ **Current Schema**
- **todos** table: Main todo items with multi-tenant support
- **alembic_version** table: Migration tracking

## 🚀 Quick Start

### Making Database Changes

**For Quick Reference**: See [QUICK_DB_REFERENCE.md](QUICK_DB_REFERENCE.md)

**For Detailed Guide**: See [DATABASE_DEVELOPMENT.md](DATABASE_DEVELOPMENT.md)

### Essential Commands

```bash
# Check current status
python -m alembic current

# Add new field to existing model, then:
python -m alembic revision --autogenerate -m "Add new_field to todos"
python -m alembic upgrade head

# View current schema
sqlite3 database.db ".schema todos"
```

## 🔄 Database Lifecycle

1. **Development**: Make model changes
2. **Migration**: Generate migration with `alembic revision --autogenerate`
3. **Review**: Check generated migration file
4. **Apply**: Run `alembic upgrade head`
5. **Verify**: Test the changes

## 📋 Current Schema

### todos Table
```sql
CREATE TABLE todos (
    id INTEGER NOT NULL PRIMARY KEY,
    tenant_id VARCHAR(255) NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    completed BOOLEAN NOT NULL,
    created_by_user_id INTEGER,
    created_at DATETIME DEFAULT (CURRENT_TIMESTAMP) NOT NULL,
    updated_at DATETIME DEFAULT (CURRENT_TIMESTAMP) NOT NULL
);
CREATE INDEX ix_todos_id ON todos (id);
CREATE INDEX ix_todos_tenant_id ON todos (tenant_id);
```

## 🛠️ Usage in Application Code

### Getting Database Session

```python
from src.database.session import get_async_session

async def some_function():
    async for session in get_async_session():
        # Use session here
        todos = await session.execute(select(Todo).where(Todo.tenant_id == "tenant1"))
        break
```

### Using Models

```python
from src.models import Todo

# Create
todo = Todo(
    tenant_id="tenant1",
    title="Learn FastAPI",
    description="Complete the tutorial",
    completed=False
)

# Convert to dict for API response
todo_dict = todo.to_dict()
```

## 🔍 Monitoring & Debugging

### Check Database
```bash
# List tables
sqlite3 database.db ".tables"

# View specific table data
sqlite3 database.db "SELECT * FROM todos LIMIT 5;"

# Check migration status
python -m alembic current
python -m alembic history
```

### Common Issues
- **Migration not detected**: Check model imports in `alembic/env.py`
- **Module not found**: Use `python -m alembic` instead of `alembic`
- **Database locked**: Restart application or close connections

## 🎯 Best Practices

1. **Always use BaseModel** for new models (includes tenant_id automatically)
2. **Review migrations** before applying them
3. **Use descriptive migration messages**
4. **Test migrations** in development first
5. **Backup database** before major changes
6. **Include comments** in column definitions

## 📚 Additional Resources

- [DATABASE_DEVELOPMENT.md](DATABASE_DEVELOPMENT.md) - Complete development guide
- [QUICK_DB_REFERENCE.md](QUICK_DB_REFERENCE.md) - Quick reference commands
- [SQLAlchemy Async Docs](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)

---

**Database Layer Status**: ✅ **Ready for Development**

Current migration: `3cf4a74673ae` (Create initial todo table) 