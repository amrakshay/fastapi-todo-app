from typing import Optional, List
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from src.core import BaseRepository, Pageable
from ..db_models.todo_model import Todo
from ...api_schemas.todo_schemas import TodoCreate, TodoUpdate, TodoFilter


class TodoRepository(BaseRepository[Todo]):
    """
    Repository class for todo database operations.
    
    Extends BaseRepository to leverage common CRUD operations
    while providing todo-specific business logic.
    Uses session context for tenant isolation - singleton-friendly.
    """

    def __init__(self, session: AsyncSession):
        """Initialize TodoRepository with base repository functionality."""
        super().__init__(session, Todo)

    async def create_todo(self, todo_data: TodoCreate, created_by_user_id: Optional[int] = None) -> Todo:
        """
        Create a new todo item using base repository.
        
        Args:
            todo_data: Todo creation data
            created_by_user_id: Optional override for created_by_user_id
            
        Returns:
            Todo: Created todo item
        """
        kwargs = {
            'title': todo_data.title,
            'description': todo_data.description,
            'completed': todo_data.completed
        }
        
        # Override created_by_user_id if provided
        if created_by_user_id is not None:
            kwargs['created_by_user_id'] = created_by_user_id
            
        return await self.create(**kwargs)

    async def update_todo(self, todo_id: int, todo_data: TodoUpdate) -> Optional[Todo]:
        """Update an existing todo item using base repository."""
        update_data = todo_data.model_dump(exclude_unset=True)
        if not update_data:
            return None
        return await self.update(todo_id, **update_data)

    async def toggle_completion(self, todo_id: int) -> Optional[Todo]:
        """Toggle the completion status of a todo item."""
        todo = await self.get_by_id(todo_id)
        if not todo:
            return None
        return await self.update(todo_id, completed=not todo.completed)

    async def list_todos(
        self,
        filter_obj: Optional[TodoFilter] = None,
        page_number: int = 0,
        size: int = 10,
        sort: Optional[List[str]] = None
    ) -> Pageable:
        """
        List todos with pagination using base repository.
        
        Leverages BaseRepository.list_records with todo-specific filtering.
        """
        return await self.list_records(filter_obj, page_number, size, sort)

    def _apply_filters(self, query, filter_obj: TodoFilter):
        """
        Override base filtering to add todo-specific filters.
        
        Extends BaseRepository._apply_filters with todo business logic.
        """
        # Apply base filters first (includes automatic tenant filtering)
        query = super()._apply_filters(query, filter_obj)

        # Add todo-specific filters
        if filter_obj.title:
            if filter_obj.exact_match:
                query = query.where(Todo.title == filter_obj.title)
            else:
                query = query.where(Todo.title.ilike(f"%{filter_obj.title}%"))

        if filter_obj.completed is not None:
            query = query.where(Todo.completed == filter_obj.completed)

        if filter_obj.created_by_user_id is not None:
            query = query.where(Todo.created_by_user_id == filter_obj.created_by_user_id)

        return query

    async def get_todo_stats(self) -> dict:
        """
        Get enhanced statistics for todo items.
        
        Extends base stats with todo-specific metrics.
        Uses automatic tenant filtering from session context.
        """
        base_stats = await self.get_stats()

        # Get completion statistics with automatic tenant filtering
        tenant_id = self._get_tenant_id()
        completed_query = select(func.count(Todo.id)).where(
            Todo.tenant_id == tenant_id,
            Todo.completed == True
        )
        completed_result = await self.session.execute(completed_query)
        completed_count = completed_result.scalar_one()

        total_count = base_stats["total"]
        pending_count = total_count - completed_count
        completion_rate = (completed_count / total_count * 100) if total_count > 0 else 0

        return {
            **base_stats,
            "statistics": {
                "total": total_count,
                "completed": completed_count,
                "pending": pending_count,
                "completion_rate": round(completion_rate, 2)
            }
        }

    async def bulk_update_completion(self, todo_ids: List[int], completed: bool) -> dict:
        """
        Bulk update completion status for multiple todos.
        
        Uses base repository methods for consistent behavior.
        """
        updated_count = 0
        failed_ids = []

        for todo_id in todo_ids:
            try:
                todo = await self.update(todo_id, completed=completed)
                if todo:
                    updated_count += 1
                else:
                    failed_ids.append(todo_id)
            except Exception:
                failed_ids.append(todo_id)

        result = {
            "message": f"Updated {updated_count} todos",
            "updated_count": updated_count,
            "total_requested": len(todo_ids)
        }

        if failed_ids:
            result["failed_ids"] = failed_ids
            result["failed_count"] = len(failed_ids)

        return result 