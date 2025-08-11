from typing import Optional, List
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.core import Pageable
from ..services.todo_service import TodoService
from ..api_schemas import TodoCreate, TodoUpdate, TodoResponse, TodoFilter, TodoToggleResponse


class TodoController:
    """
    Controller class for orchestrating todo operations and handling HTTP concerns.
    
    Singleton-friendly design - uses session context through service layer.
    Follows PAIG enterprise patterns for dependency injection.
    """

    def __init__(self, session: AsyncSession):
        """
        Initialize controller with session only.
        
        Args:
            session: Async SQLAlchemy session
        """
        print(f"Initializing TodoController with session: {session}")
        self.service = TodoService(session)

    async def create_todo(self, todo_data: TodoCreate) -> TodoResponse:
        """Orchestrate todo creation"""
        try:
            todo = await self.service.create_todo(todo_data)
            return TodoResponse.model_validate(todo)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to create todo: {str(e)}")

    async def get_todo(self, todo_id: int) -> TodoResponse:
        """Orchestrate getting a specific todo"""
        try:
            todo = await self.service.get_todo_by_id(todo_id)
            if not todo:
                raise HTTPException(status_code=404, detail=f"Todo with ID {todo_id} not found")
            
            return TodoResponse.model_validate(todo)
        except HTTPException:
            raise  # Re-raise HTTP exceptions as-is
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to retrieve todo: {str(e)}")

    async def update_todo(self, todo_id: int, todo_data: TodoUpdate) -> TodoResponse:
        """Orchestrate todo update"""
        try:
            todo = await self.service.update_todo(todo_id, todo_data)
            if not todo:
                raise HTTPException(status_code=404, detail=f"Todo with ID {todo_id} not found")
            
            return TodoResponse.model_validate(todo)
        except ValueError as e:
            # Business logic errors become HTTP 400
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to update todo: {str(e)}")

    async def delete_todo(self, todo_id: int) -> dict:
        """Orchestrate todo deletion"""
        try:
            success = await self.service.delete_todo(todo_id)
            if not success:
                raise HTTPException(status_code=404, detail=f"Todo with ID {todo_id} not found")
            
            return {"message": f"Todo {todo_id} deleted successfully"}
        except HTTPException:
            raise  # Re-raise HTTP exceptions as-is
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to delete todo: {str(e)}")

    async def toggle_todo_completion(self, todo_id: int) -> TodoToggleResponse:
        """Orchestrate toggling todo completion"""
        try:
            todo = await self.service.toggle_todo_completion(todo_id)
            if not todo:
                raise HTTPException(status_code=404, detail=f"Todo with ID {todo_id} not found")
            
            status = "completed" if todo.completed else "reopened"
            return TodoToggleResponse(
                id=todo.id,
                completed=todo.completed,
                message=f"Todo {todo_id} {status} successfully"
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to toggle todo: {str(e)}")

    async def list_todos(
        self,
        page_number: int = 0,
        size: int = 10,
        filters: Optional[TodoFilter] = None,
        sort: Optional[List[str]] = None
    ) -> Pageable:
        """
        Orchestrate listing todos.
        
        Returns Pageable following PAIG enterprise patterns.
        """
        try:
            # Service returns Pageable directly - we just need to convert content to TodoResponse
            pageable = await self.service.list_todos(page_number, size, filters, sort)
            
            # Convert content items to TodoResponse
            response_items = [TodoResponse.model_validate(todo) for todo in pageable.content]
            
            # Create new Pageable with converted content
            return Pageable(
                content=response_items,
                totalPages=pageable.totalPages,
                totalElements=pageable.totalElements,
                last=pageable.last,
                size=pageable.size,
                number=pageable.number,
                sort=pageable.sort,
                numberOfElements=pageable.numberOfElements,
                first=pageable.first,
                empty=pageable.empty
            )
        except ValueError as e:
            # Business logic errors become HTTP 400
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to list todos: {str(e)}")

    async def get_todo_stats(self) -> dict:
        """Orchestrate getting todo statistics"""
        try:
            return await self.service.get_todo_stats()
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to get statistics: {str(e)}")

    async def bulk_update_completion(self, todo_ids: List[int], completed: bool) -> dict:
        """Orchestrate bulk completion update"""
        try:
            return await self.service.bulk_update_completion(todo_ids, completed)
        except ValueError as e:
            # Business logic errors become HTTP 400
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to bulk update todos: {str(e)}") 