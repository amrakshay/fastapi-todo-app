from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession

from src.core import Pageable, get_user_id
from ..database import Todo, TodoRepository
from ..api_schemas import TodoCreate, TodoUpdate, TodoFilter, TodoToggleResponse


class TodoService:
    """
    Service class for todo business logic and operations.
    
    Singleton-friendly design - uses session context for tenant/user isolation.
    """

    def __init__(self, session: AsyncSession):
        """
        Initialize TodoService.
        
        Args:
            session: Async SQLAlchemy session
        """
        self.repository = TodoRepository(session)

    async def create_todo(self, todo_data: TodoCreate) -> Todo:
        """Create a new todo with business logic validation"""
        # Business rule: Auto-assign user if available from session context
        user_id = get_user_id()
        
        todo = await self.repository.create_todo(todo_data, user_id)
        return todo

    async def get_todo_by_id(self, todo_id: int) -> Optional[Todo]:
        """Get a specific todo by ID"""
        return await self.repository.get_by_id(todo_id)

    async def update_todo(self, todo_id: int, todo_data: TodoUpdate) -> Optional[Todo]:
        """Update an existing todo with business validation"""
        # Business rule: Validate that at least one field is provided
        update_fields = todo_data.model_dump(exclude_unset=True)
        if not update_fields:
            raise ValueError("No fields provided for update")

        return await self.repository.update_todo(todo_id, todo_data)

    async def delete_todo(self, todo_id: int) -> bool:
        """Delete a todo"""
        return await self.repository.delete(todo_id)

    async def toggle_todo_completion(self, todo_id: int) -> Optional[Todo]:
        """Toggle todo completion status"""
        return await self.repository.toggle_completion(todo_id)

    async def list_todos(
        self,
        page_number: int = 0,
        size: int = 10,
        filters: Optional[TodoFilter] = None,
        sort: Optional[List[str]] = None
    ) -> Pageable:
        """
        List todos with business logic for pagination and validation.
        
        Returns Pageable following PAIG enterprise patterns.
        """
        # Business rule: Validate pagination parameters
        if page_number < 0:
            raise ValueError("Page number must be >= 0")
        if size <= 0 or size > 100:
            raise ValueError("Page size must be between 1 and 100")

        # Use repository's list_todos which returns Pageable directly
        return await self.repository.list_todos(filters, page_number, size, sort)

    async def get_todo_stats(self) -> dict:
        """Get todo statistics with business context"""
        return await self.repository.get_todo_stats()

    async def bulk_update_completion(self, todo_ids: List[int], completed: bool) -> dict:
        """Bulk update completion status with business rules"""
        # Business rule: Validate input
        if not todo_ids:
            raise ValueError("No todo IDs provided")
        
        # Business rule: Limit bulk operations
        if len(todo_ids) > 50:
            raise ValueError("Cannot update more than 50 todos at once")

        return await self.repository.bulk_update_completion(todo_ids, completed)

    async def validate_todo_exists(self, todo_id: int) -> Todo:
        """Business logic: Validate todo exists and return it"""
        todo = await self.repository.get_by_id(todo_id)
        if not todo:
            raise ValueError(f"Todo with ID {todo_id} not found")
        return todo 