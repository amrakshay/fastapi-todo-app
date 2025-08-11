from typing import List, Optional
from fastapi import APIRouter, Depends, Query, Body
from sqlalchemy.ext.asyncio import AsyncSession

from src.core import Pageable
from src.core.singleton_utils import SingletonDepends
from src.database.session import get_async_session
from ..controllers import TodoController
from ..api_schemas import TodoCreate, TodoUpdate, TodoResponse, TodoFilter, TodoToggleResponse

# Create router
todo_router = APIRouter(prefix="/todos", tags=["Todos"])

# Create singleton controller dependency following PAIG patterns
# Note: Controller requires a session, so we instantiate with one session and reuse
async def get_todo_controller(
    session: AsyncSession = Depends(get_async_session)
) -> TodoController:
    """Get singleton TodoController instance with session."""
    return SingletonDepends(TodoController, called_inside_fastapi_depends=True)(session)


@todo_router.post("", response_model=TodoResponse, status_code=201)
async def create_todo(
    todo_data: TodoCreate,
    controller: TodoController = Depends(get_todo_controller)
) -> TodoResponse:
    """
    Create a new todo item.
    
    Args:
        todo_data: Todo creation data
        controller: Todo controller (singleton)
    
    Returns:
        TodoResponse: Created todo item
    """
    return await controller.create_todo(todo_data)


@todo_router.get("", response_model=Pageable, response_model_exclude_none=True, response_model_exclude_unset=True)
async def list_todos(
    filter: TodoFilter = Depends(),
    page: int = Query(0, description="The page number to retrieve"),
    size: int = Query(10, description="The number of items per page"),
    sort: List[str] = Query([], description="The sort options"),
    controller: TodoController = Depends(get_todo_controller)
) -> Pageable:
    """
    List todos with pagination, filtering, and sorting.
    
    Follows PAIG enterprise patterns for list endpoints.
    
    Args:
        filter: Filter criteria following PAIG BaseAPIFilter pattern
        page: Page number (0-based) - PAIG standard
        size: Number of items per page - PAIG standard
        sort: Sort fields (e.g., 'title', '-createTime') - PAIG standard
        controller: Todo controller (singleton)
    
    Returns:
        Pageable: PAIG standard paginated response
    """
    return await controller.list_todos(page, size, filter, sort)


@todo_router.get("/{todo_id}", response_model=TodoResponse)
async def get_todo(
    todo_id: int,
    controller: TodoController = Depends(get_todo_controller)
) -> TodoResponse:
    """
    Get a specific todo by ID.
    
    Args:
        todo_id: ID of the todo to retrieve
        controller: Todo controller (singleton)
    
    Returns:
        TodoResponse: Todo item details
    """
    return await controller.get_todo(todo_id)


@todo_router.put("/{todo_id}", response_model=TodoResponse)
async def update_todo(
    todo_id: int,
    todo_data: TodoUpdate,
    controller: TodoController = Depends(get_todo_controller)
) -> TodoResponse:
    """
    Update a specific todo by ID.
    
    Args:
        todo_id: ID of the todo to update
        todo_data: Todo update data
        controller: Todo controller (singleton)
    
    Returns:
        TodoResponse: Updated todo item
    """
    return await controller.update_todo(todo_id, todo_data)


@todo_router.delete("/{todo_id}")
async def delete_todo(
    todo_id: int,
    controller: TodoController = Depends(get_todo_controller)
) -> dict:
    """
    Delete a specific todo by ID.
    
    Args:
        todo_id: ID of the todo to delete
        controller: Todo controller (singleton)
    
    Returns:
        dict: Success message
    """
    return await controller.delete_todo(todo_id)


@todo_router.patch("/{todo_id}/toggle", response_model=TodoToggleResponse)
async def toggle_todo_completion(
    todo_id: int,
    controller: TodoController = Depends(get_todo_controller)
) -> TodoToggleResponse:
    """
    Toggle the completion status of a todo.
    
    Args:
        todo_id: ID of the todo to toggle
        controller: Todo controller (singleton)
    
    Returns:
        TodoToggleResponse: Updated completion status
    """
    return await controller.toggle_todo_completion(todo_id)


@todo_router.get("/stats/summary")
async def get_todo_stats(
    controller: TodoController = Depends(get_todo_controller)
) -> dict:
    """
    Get todo statistics for the current tenant.
    
    Args:
        controller: Todo controller (singleton)
    
    Returns:
        dict: Todo statistics including total, completed, pending counts
    """
    return await controller.get_todo_stats()


@todo_router.patch("/bulk/completion")
async def bulk_update_completion(
    todo_ids: List[int] = Body(..., description="List of todo IDs to update"),
    completed: bool = Body(..., description="New completion status"),
    controller: TodoController = Depends(get_todo_controller)
) -> dict:
    """
    Bulk update completion status for multiple todos.
    
    Args:
        todo_ids: List of todo IDs to update
        completed: New completion status
        controller: Todo controller (singleton)
    
    Returns:
        dict: Bulk update results with success/failure counts
    """
    return await controller.bulk_update_completion(todo_ids, completed) 