# Database Development Guide

This guide explains how to manage database schema changes, add new tables, and work with Alembic migrations in this todo application.

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Adding New Models/Tables](#adding-new-modelstables)
3. [Modifying Existing Models](#modifying-existing-models)
4. [Migration Workflow](#migration-workflow)
5. [Best Practices](#best-practices)
6. [Troubleshooting](#troubleshooting)
7. [Advanced Operations](#advanced-operations)

---

## Prerequisites

Before making database changes, ensure:

1. **Virtual environment is activated**:
   ```bash
   source .venv/bin/activate
   ```

2. **All dependencies are installed**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Database connection is working**:
   ```bash
   python -c "from src.database.connection import get_database_url; print(get_database_url())"
   ```

---

## Adding New Models/Tables

### Step 1: Create the Model Class

Create a new model file in `src/models/`:

```python
# src/models/category.py
from sqlalchemy import Column, String, Text, Boolean
from src.database.base import BaseModel


class Category(BaseModel):
    """
    Category model for organizing todos
    """
    __tablename__ = "categories"

    # Model-specific fields
    name = Column(String(100), nullable=False, comment="Category name")
    description = Column(Text, nullable=True, comment="Category description")
    active = Column(Boolean, default=True, nullable=False, comment="Category status")
    
    def __repr__(self):
        return f"<Category(id={self.id}, tenant_id='{self.tenant_id}', name='{self.name}')>"
    
    def to_dict(self):
        return {
            "id": self.id,
            "tenant_id": self.tenant_id,
            "name": self.name,
            "description": self.description,
            "active": self.active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
```

### Step 2: Register the Model

Update `src/models/__init__.py`:

```python
# Models module
from .todo import Todo
from .category import Category  # Add new import

__all__ = ["Todo", "Category"]  # Add to __all__
```

### Step 3: Import in Alembic Environment

Update `alembic/env.py` to include the new model:

```python
# Import all models so they are registered with SQLAlchemy
from src.models import Todo, Category  # Add Category
```

### Step 4: Generate Migration

```bash
python -m alembic revision --autogenerate -m "Add categories table"
```

### Step 5: Review Generated Migration

Check the generated file in `alembic/versions/` and verify:
- All fields are correctly detected
- Indexes are properly created
- Foreign key relationships (if any) are correct

### Step 6: Apply Migration

```bash
python -m alembic upgrade head
```

---

## Modifying Existing Models

### Example: Adding a field to Todo model

1. **Modify the model**:
   ```python
   # src/models/todo.py
   class Todo(BaseModel):
       # ... existing fields ...
       priority = Column(String(20), default="medium", nullable=False, comment="Todo priority level")
   ```

2. **Generate migration**:
   ```bash
   python -m alembic revision --autogenerate -m "Add priority field to todos"
   ```

3. **Review and apply**:
   ```bash
   # Review the generated migration file first
   python -m alembic upgrade head
   ```

---

## Migration Workflow

### Standard Workflow

```bash
# 1. Make model changes in src/models/
# 2. Generate migration
python -m alembic revision --autogenerate -m "Descriptive migration message"

# 3. Review generated migration in alembic/versions/
# 4. Apply migration
python -m alembic upgrade head

# 5. Verify changes
sqlite3 database.db ".schema table_name"
```

### Important Commands

```bash
# Check current migration status
python -m alembic current

# Show migration history
python -m alembic history

# Upgrade to specific revision
python -m alembic upgrade <revision_id>

# Downgrade to previous revision
python -m alembic downgrade -1

# Show SQL that would be executed (without running)
python -m alembic upgrade head --sql
```

---

## Best Practices

### 1. **Always Use BaseModel**
```python
# ✅ GOOD
class MyModel(BaseModel):
    pass

# ❌ BAD
class MyModel(Base):
    pass
```

### 2. **Include Comments in Columns**
```python
# ✅ GOOD
name = Column(String(100), nullable=False, comment="User's full name")

# ❌ BAD
name = Column(String(100), nullable=False)
```

### 3. **Implement to_dict() Method**
```python
def to_dict(self):
    return {
        "id": self.id,
        "tenant_id": self.tenant_id,
        # ... other fields
        "created_at": self.created_at.isoformat() if self.created_at else None,
        "updated_at": self.updated_at.isoformat() if self.updated_at else None,
    }
```

### 4. **Use Descriptive Migration Messages**
```bash
# ✅ GOOD
python -m alembic revision --autogenerate -m "Add user_preferences table with notification settings"

# ❌ BAD
python -m alembic revision --autogenerate -m "Update"
```

### 5. **Always Review Generated Migrations**
- Check field types and constraints
- Verify indexes are appropriate
- Ensure foreign keys are correct
- Test both upgrade and downgrade

### 6. **Backup Before Major Changes**
```bash
# Backup database before major migrations
cp database.db database.db.backup.$(date +%Y%m%d_%H%M%S)
```

---

## Troubleshooting

### Issue: "ModuleNotFoundError" during migration

**Problem**: Alembic can't find modules
```
ModuleNotFoundError: No module named 'privacera_shield_common'
```

**Solution**: Use `python -m alembic` instead of just `alembic`
```bash
# ✅ CORRECT
python -m alembic revision --autogenerate -m "Message"

# ❌ WRONG
alembic revision --autogenerate -m "Message"
```

### Issue: Migration doesn't detect changes

**Problem**: Model changes not detected in autogenerate

**Solutions**:
1. Ensure model is imported in `alembic/env.py`
2. Check if model inherits from `BaseModel`
3. Verify `__tablename__` is set correctly

### Issue: Database locked

**Problem**: SQLite database is locked

**Solutions**:
```bash
# Close any existing connections
python -c "
import asyncio
from src.database.connection import close_database_connection
asyncio.run(close_database_connection())
"

# Or restart the application
```

### Issue: Need to rollback migration

```bash
# Check current revision
python -m alembic current

# Rollback to previous migration
python -m alembic downgrade -1

# Or rollback to specific revision
python -m alembic downgrade <revision_id>
```

---

## Advanced Operations

### Custom Migration (Non-Auto Generated)

```bash
# Create empty migration
python -m alembic revision -m "Custom data migration"
```

Then edit the generated file:
```python
def upgrade() -> None:
    # Custom SQL or Python code
    op.execute("UPDATE todos SET priority = 'medium' WHERE priority IS NULL")

def downgrade() -> None:
    # Reverse operation
    pass
```

### Adding Indexes

```python
# In model
class Todo(BaseModel):
    title = Column(String(255), nullable=False, index=True)  # Simple index
    
# Or in migration
def upgrade() -> None:
    op.create_index('ix_todos_title_tenant', 'todos', ['title', 'tenant_id'])
```

### Foreign Key Relationships

```python
from sqlalchemy import ForeignKey
from sqlalchemy.orm import relationship

class Todo(BaseModel):
    category_id = Column(Integer, ForeignKey('categories.id'), nullable=True)
    
    # Relationship (optional, for ORM queries)
    category = relationship("Category", back_populates="todos")
```

### Data Seeding

Create a script for initial data:
```python
# scripts/seed_data.py
import asyncio
from src.database.session import get_async_session
from src.models import Category

async def seed_categories():
    async for session in get_async_session():
        default_categories = [
            Category(tenant_id="default", name="Work", description="Work-related todos"),
            Category(tenant_id="default", name="Personal", description="Personal todos"),
        ]
        session.add_all(default_categories)
        await session.commit()
        break

if __name__ == "__main__":
    asyncio.run(seed_categories())
```

---

## Database Schema Information

### Current Tables

1. **todos**: Main todo items with multi-tenant support
   - Fields: id, tenant_id, title, description, completed, created_by_user_id, created_at, updated_at
   - Indexes: id (PK), tenant_id

2. **alembic_version**: Migration tracking (managed by Alembic)

### Multi-Tenant Isolation

All tables include `tenant_id` field for data isolation:
- Always filter by `tenant_id` in queries
- Index on `tenant_id` for performance
- Consider composite indexes for frequently queried field combinations

---

## Quick Reference

```bash
# Common Commands
python -m alembic revision --autogenerate -m "Message"  # Create migration
python -m alembic upgrade head                           # Apply all migrations
python -m alembic current                               # Show current revision
python -m alembic history                               # Show migration history
python -m alembic downgrade -1                         # Rollback one migration

# Database Inspection
sqlite3 database.db ".tables"                          # List tables
sqlite3 database.db ".schema table_name"               # Show table schema
sqlite3 database.db "SELECT * FROM alembic_version;"   # Check migration version
```

---

**Remember**: Always test migrations in a development environment before applying to production! 