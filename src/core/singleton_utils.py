from typing import Type, TypeVar, Dict, Any, Callable
from fastapi import Depends
import asyncio
import weakref
from src.logging_config import get_privacera_logger

logger = get_privacera_logger()

T = TypeVar('T')

# Global registry for singleton instances
_singleton_instances: Dict[Type, Any] = {}
# Keep track of instances for cleanup
_cleanup_callbacks: Dict[Type, Callable] = {}


class SingletonDepends:
    """
    Singleton dependency provider following PAIG enterprise patterns.
    
    Creates a single instance of the dependency class and reuses it.
    Useful for controllers that don't have request-specific state.
    Improved with better cleanup handling for testing and database connections.
    """
    
    def __init__(self, dependency_class: Type[T], called_inside_fastapi_depends: bool = True):
        """
        Initialize singleton dependency provider.
        
        Args:
            dependency_class: The class to create singleton instance of
            called_inside_fastapi_depends: Flag to indicate FastAPI usage
        """
        self.dependency_class = dependency_class
        self.called_inside_fastapi_depends = called_inside_fastapi_depends
    
    def __call__(self, *args, **kwargs) -> T:
        """
        Get or create singleton instance.
        
        Args:
            *args: Runtime arguments (usually injected dependencies)
            **kwargs: Runtime keyword arguments
            
        Returns:
            Singleton instance of the dependency class
        """
        if self.dependency_class not in _singleton_instances:
            instance = self.dependency_class(*args, **kwargs)
            _singleton_instances[self.dependency_class] = instance
            
            # Register cleanup callback for instances that might need it
            if hasattr(instance, 'cleanup') and callable(getattr(instance, 'cleanup')):
                _cleanup_callbacks[self.dependency_class] = instance.cleanup
                logger.debug(f"Registered cleanup callback for singleton {self.dependency_class.__name__}")
            
            # Special handling for controllers with database sessions
            if hasattr(instance, 'service') and hasattr(instance.service, 'repository'):
                repo = instance.service.repository
                if hasattr(repo, 'session'):
                    def cleanup_session():
                        """Cleanup function for database session"""
                        try:
                            session = repo.session
                            if session:
                                asyncio.create_task(session.close())
                                logger.debug(f"Scheduled session cleanup for {self.dependency_class.__name__}")
                        except Exception as e:
                            logger.error(f"Error during session cleanup for {self.dependency_class.__name__}: {e}")
                    
                    _cleanup_callbacks[self.dependency_class] = cleanup_session
                    logger.debug(f"Registered session cleanup for singleton {self.dependency_class.__name__}")
            
            logger.debug(f"Created singleton instance of {self.dependency_class.__name__}")
        
        return _singleton_instances[self.dependency_class]


def clear_singletons():
    """
    Clear all singleton instances with proper cleanup.
    
    Useful for testing and cleanup.
    """
    global _singleton_instances, _cleanup_callbacks
    
    logger.debug(f"Clearing {len(_singleton_instances)} singleton instances")
    
    # Run cleanup callbacks first
    for dependency_class, cleanup_callback in _cleanup_callbacks.items():
        try:
            logger.debug(f"Running cleanup for {dependency_class.__name__}")
            
            if asyncio.iscoroutinefunction(cleanup_callback):
                # For async cleanup, we need to run in an event loop
                try:
                    loop = asyncio.get_event_loop()
                    if loop.is_running():
                        # If loop is running, schedule cleanup for later
                        asyncio.create_task(cleanup_callback())
                        logger.debug(f"Scheduled async cleanup for {dependency_class.__name__}")
                    else:
                        loop.run_until_complete(cleanup_callback())
                        logger.debug(f"Completed async cleanup for {dependency_class.__name__}")
                except RuntimeError:
                    # No event loop, create one
                    asyncio.run(cleanup_callback())
                    logger.debug(f"Created new loop for cleanup of {dependency_class.__name__}")
            else:
                cleanup_callback()
                logger.debug(f"Completed sync cleanup for {dependency_class.__name__}")
                
        except Exception as e:
            # Ignore cleanup errors to avoid test failures
            logger.error(f"Error during cleanup of {dependency_class.__name__}: {e}")
    
    # Clear registries
    cleared_count = len(_singleton_instances)
    _singleton_instances.clear()
    _cleanup_callbacks.clear()
    
    logger.debug(f"Cleared {cleared_count} singleton instances and cleanup callbacks")


def register_singleton_cleanup(dependency_class: Type, cleanup_func: Callable):
    """
    Register a cleanup function for a singleton dependency.
    
    Args:
        dependency_class: The dependency class type
        cleanup_func: Function to call when clearing singletons
    """
    _cleanup_callbacks[dependency_class] = cleanup_func
    logger.debug(f"Registered external cleanup for {dependency_class.__name__}")


async def cleanup_database_singletons():
    """
    Async cleanup specifically for database-related singletons.
    
    This function can be called during application shutdown to ensure
    proper cleanup of database connections held by singleton instances.
    """
    logger.info("Starting database singleton cleanup")
    
    for dependency_class, instance in _singleton_instances.items():
        try:
            # Check if this singleton has database connections
            if hasattr(instance, 'service') and hasattr(instance.service, 'repository'):
                repo = instance.service.repository
                if hasattr(repo, 'session'):
                    session = repo.session
                    if session:
                        await session.close()
                        logger.debug(f"Closed database session for {dependency_class.__name__}")
        except Exception as e:
            logger.error(f"Error cleaning up database connection for {dependency_class.__name__}: {e}")
    
    logger.info("Completed database singleton cleanup")


# Example usage functions following PAIG patterns
def create_singleton_controller_dependency(controller_class: Type[T]) -> Callable:
    """
    Create a singleton controller dependency for FastAPI.
    
    Args:
        controller_class: The controller class to create singleton of
        
    Returns:
        Callable that can be used with FastAPI Depends()
        
    Example:
        from src.database.session import get_async_session
        from src.todo.controllers import TodoController
        
        todo_controller_instance = Depends(SingletonDepends(TodoController, called_inside_fastapi_depends=True))
        
        @router.get("/")
        async def list_todos(
            session: AsyncSession = Depends(get_async_session),
            controller: TodoController = todo_controller_instance
        ):
            # controller is a singleton, session is per-request
            return await controller.list_todos()
    """
    return Depends(SingletonDepends(controller_class, called_inside_fastapi_depends=True)) 