from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from src.database.connection import get_async_engine
from src.logging_config import get_privacera_logger

logger = get_privacera_logger()

# Create async session factory - Note: This creates a factory, not the session itself
def get_session_factory():
    """Get a session factory bound to the current engine"""
    return async_sessionmaker(
        bind=get_async_engine(),
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=True,
        autocommit=False,
    )


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency to get async database session with improved cleanup
    
    Yields:
        AsyncSession: Database session
    """
    session_factory = get_session_factory()
    session = None
    
    try:
        session = session_factory()
        logger.debug("Created new database session")
        yield session
        
        # If we get here, the operation was successful
        await session.commit()
        logger.debug("Session committed successfully")
        
    except Exception as e:
        logger.error(f"Session error occurred: {e}")
        if session:
            try:
                await session.rollback()
                logger.debug("Session rolled back due to error")
            except Exception as rollback_error:
                logger.error(f"Error during rollback: {rollback_error}")
        raise
    finally:
        if session:
            try:
                await session.close()
                logger.debug("Session closed successfully")
            except Exception as close_error:
                logger.error(f"Error closing session: {close_error}")


async def create_async_session() -> AsyncSession:
    """
    Create a standalone async session (use with caution - must be closed manually)
    
    Returns:
        AsyncSession: Database session that must be closed manually
    """
    session_factory = get_session_factory()
    session = session_factory()
    logger.debug("Created standalone database session")
    return session


class DatabaseManager:
    """
    Database manager for handling async operations with improved connection management
    """
    
    @staticmethod
    async def create_tables():
        """
        Create all database tables
        """
        from src.database.base import Base
        from src.database.connection import get_async_engine
        
        logger.info("Creating database tables...")
        engine = get_async_engine()
        
        try:
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
                logger.info("Database tables created successfully")
        except Exception as e:
            logger.error(f"Error creating database tables: {e}")
            raise
    
    @staticmethod
    async def drop_tables():
        """
        Drop all database tables
        """
        from src.database.base import Base
        from src.database.connection import get_async_engine
        
        logger.info("Dropping database tables...")
        engine = get_async_engine()
        
        try:
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.drop_all)
                logger.info("Database tables dropped successfully")
        except Exception as e:
            logger.error(f"Error dropping database tables: {e}")
            raise
    
    @staticmethod
    async def cleanup_connections():
        """
        Clean up all database connections and close the engine
        """
        from src.database.connection import close_database_connection
        
        try:
            await close_database_connection()
            logger.info("Database connections cleaned up successfully")
        except Exception as e:
            logger.error(f"Error cleaning up database connections: {e}")
            raise 