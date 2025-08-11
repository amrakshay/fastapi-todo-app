from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

from src.core import BaseView, BaseAPIFilter


class TodoBase(BaseModel):
    """Base todo schema with common fields"""
    title: str = Field(..., min_length=1, max_length=255, description="Todo title")
    description: Optional[str] = Field(None, description="Optional todo description")
    completed: bool = Field(False, description="Completion status")


class TodoCreate(TodoBase):
    """Schema for creating a new todo"""
    pass


class TodoUpdate(BaseModel):
    """Schema for updating an existing todo"""
    title: Optional[str] = Field(None, min_length=1, max_length=255, description="Todo title")
    description: Optional[str] = Field(None, description="Optional todo description")
    completed: Optional[bool] = Field(None, description="Completion status")


class TodoResponse(BaseView):
    """
    Schema for todo response, extending PAIG BaseView.
    
    Follows PAIG enterprise patterns with camelCase aliases.
    Inherits: id, tenantId, createTime, updateTime from BaseView.
    """
    title: str = Field(..., description="Todo title")
    description: Optional[str] = Field(None, description="Optional todo description")
    completed: bool = Field(..., description="Completion status")
    created_by_user_id: Optional[int] = Field(None, description="ID of user who created this todo", alias="createdByUserId")


class TodoFilter(BaseAPIFilter):
    """
    Schema for filtering todo items, extending PAIG BaseAPIFilter.
    
    Follows PAIG enterprise patterns with camelCase aliases.
    Inherits: id, tenantId, createTimeFrom, createTimeTo, etc. from BaseAPIFilter.
    """
    title: Optional[str] = Field(None, description="Filter by title (partial match)")
    completed: Optional[bool] = Field(None, description="Filter by completion status")
    created_by_user_id: Optional[int] = Field(None, description="Filter by creator user ID", alias="createdByUserId")


class TodoToggleResponse(BaseModel):
    """Schema for response after toggling completion status"""
    id: int = Field(..., description="ID of the todo item")
    completed: bool = Field(..., description="New completion status")
    message: str = Field(..., description="Status message") 