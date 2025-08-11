from sqlalchemy import Column, String, Text, Boolean, Integer
from src.database.base import BaseModel


class Todo(BaseModel):
    """
    Todo model for storing todo items with multi-tenant support
    """
    __tablename__ = "todos"

    # Core todo fields
    title = Column(String(255), nullable=False, comment="Todo title")
    description = Column(Text, nullable=True, comment="Optional todo description")
    completed = Column(Boolean, default=False, nullable=False, comment="Completion status")
    
    # User tracking (optional)
    created_by_user_id = Column(Integer, nullable=True, comment="ID of user who created this todo")
    
    def __repr__(self):
        return f"<Todo(id={self.id}, tenant_id='{self.tenant_id}', title='{self.title}', completed={self.completed})>"
    
    def to_dict(self):
        """
        Convert model to dictionary for API responses
        """
        return {
            "id": self.id,
            "tenant_id": self.tenant_id,
            "title": self.title,
            "description": self.description,
            "completed": self.completed,
            "created_by_user_id": self.created_by_user_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        } 