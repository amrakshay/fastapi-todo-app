from typing import Optional
from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine
from privacera_shield_common import config_utils
from src.logging_config import get_privacera_logger

logger = get_privacera_logger()

# Global engine instance
_engine: Optional[AsyncEngine] = None


def get_database_url() -> str:
    """
    Get database URL from configuration
    
    Returns:
        str: Database connection URL
    """
    # Get from properties file using config_utils
    return config_utils.get_property_value("database.url", "sqlite+aiosqlite:///database.db")


def get_async_engine() -> AsyncEngine:
    """
    Get or create the async database engine with proper connection pool configuration
    
    Returns:
        AsyncEngine: SQLAlchemy async engine
    """
    global _engine
    
    if _engine is None:
        database_url = get_database_url()
        logger.info(f"Creating database engine with URL: {database_url}")
        
        engine_kwargs = {
            "echo": False,  # Set to True for SQL query logging
            "future": True,
        }
        
        # Add database-specific configurations
        if "sqlite" in database_url:
            # SQLite specific configuration (SQLite uses NullPool by default)
            engine_kwargs.update({
                "connect_args": {
                    "check_same_thread": False,
                    "timeout": 20,  # Connection timeout
                },
                "pool_pre_ping": True,  # Verify connections before use
                "pool_recycle": 300,    # Recycle connections every 5 minutes
            })
        else:
            # MySQL/PostgreSQL configuration with full connection pooling
            engine_kwargs.update({
                "pool_pre_ping": True,
                "pool_recycle": 3600,
                "pool_size": 10,
                "max_overflow": 20,
                "pool_timeout": 30,
            })
        
        _engine = create_async_engine(database_url, **engine_kwargs)
        logger.info("Database engine created successfully with optimized connection pool")
    
    return _engine


async def close_database_connection():
    """
    Close the database connection and clean up connection pool
    """
    global _engine
    if _engine:
        try:
            logger.info("Closing database connection and cleaning up pool...")
            await _engine.dispose()
            _engine = None
            logger.info("Database connection closed successfully")
        except Exception as e:
            logger.error(f"Error closing database connection: {e}")
            _engine = None  # Reset anyway to prevent stale references 