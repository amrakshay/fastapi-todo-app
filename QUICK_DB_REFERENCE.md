# Quick Database Reference

## 🚀 Common Operations

### Adding a New Table

1. **Create model file**: `src/models/your_model.py`
2. **Update imports**: Add to `src/models/__init__.py` and `alembic/env.py`
3. **Generate migration**: `python -m alembic revision --autogenerate -m "Add your_table"`
4. **Apply migration**: `python -m alembic upgrade head`

### Modifying Existing Table

1. **Edit model**: Update fields in `src/models/existing_model.py`
2. **Generate migration**: `python -m alembic revision --autogenerate -m "Modify existing_table"`
3. **Apply migration**: `python -m alembic upgrade head`

### Essential Commands

```bash
# Activate virtual environment
source .venv/bin/activate

# Generate migration (after model changes)
python -m alembic revision --autogenerate -m "Descriptive message"

# Apply all pending migrations
python -m alembic upgrade head

# Check current migration status
python -m alembic current

# Rollback last migration
python -m alembic downgrade -1

# View database tables
sqlite3 database.db ".tables"

# View table schema
sqlite3 database.db ".schema table_name"
```

### Model Template

```python
from sqlalchemy import Column, String, Text, Boolean, Integer
from src.database.base import BaseModel

class YourModel(BaseModel):
    """Your model description"""
    __tablename__ = "your_table_name"

    # Your fields here
    name = Column(String(255), nullable=False, comment="Field description")
    
    def to_dict(self):
        return {
            "id": self.id,
            "tenant_id": self.tenant_id,
            "name": self.name,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
```

### ⚠️ Important Notes

- **Always use `python -m alembic`** (not just `alembic`)
- **Always review** generated migrations before applying
- **Backup database** before major changes: `cp database.db database.db.backup`
- **All models must inherit from `BaseModel`** for multi-tenant support
- **Update `__init__.py` and `env.py`** when adding new models

### 🔧 Troubleshooting

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError` | Use `python -m alembic` instead of `alembic` |
| Changes not detected | Check model imports in `alembic/env.py` |
| Database locked | Restart application or close connections |
| Migration failed | Rollback with `python -m alembic downgrade -1` |

For detailed instructions, see [DATABASE_DEVELOPMENT.md](DATABASE_DEVELOPMENT.md) 