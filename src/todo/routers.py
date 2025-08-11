from fastapi import APIRouter

from .routes.todo_router import todo_router

# Main todo router aggregator
todo_main_router = APIRouter()

# Include all individual routers
todo_main_router.include_router(todo_router, tags=["Todos"]) 