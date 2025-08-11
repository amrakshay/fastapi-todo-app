from typing import Generic, TypeVar, List, Optional, Type, Any
from sqlalchemy import select, func, asc, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase
from datetime import datetime

from .base_models import BaseAPIFilter
from .paginated_response import Pageable, create_pageable_response
from .session_context import get_tenant_id, get_user_id
from src.logging_config import get_privacera_logger

logger = get_privacera_logger()

# Generic type for SQLAlchemy models
ModelType = TypeVar("ModelType", bound=DeclarativeBase)


class BaseRepository(Generic[ModelType]):
    """
    Base repository class providing common CRUD operations.
    
    Follows PAIG enterprise patterns for consistent data access layer.
    Generic implementation that can be extended for specific entities.
    Uses session context for tenant_id - singleton-friendly.
    Improved with better session management and connection cleanup.
    """

    def __init__(self, session: AsyncSession, model_class: Type[ModelType]):
        """
        Initialize repository with session and model class.
        
        Args:
            session: Async SQLAlchemy session
            model_class: The SQLAlchemy model class this repository manages
        """
        self.session = session
        self.model_class = model_class

    def _get_tenant_id(self) -> str:
        """Get tenant_id from session context."""
        tenant_id = get_tenant_id()
        if not tenant_id:
            raise ValueError("Tenant ID not available in session context")
        return tenant_id

    def _get_user_id(self) -> Optional[int]:
        """Get user_id from session context."""
        return get_user_id()

    async def create(self, **kwargs) -> ModelType:
        """Create a new record with automatic tenant and user context."""
        try:
            # Add tenant_id if the model supports it
            if hasattr(self.model_class, 'tenant_id'):
                kwargs['tenant_id'] = self._get_tenant_id()
            
            # Add created_by_user_id if not provided and model supports it
            if hasattr(self.model_class, 'created_by_user_id') and 'created_by_user_id' not in kwargs:
                user_id = self._get_user_id()
                if user_id:
                    kwargs['created_by_user_id'] = user_id
            
            new_record = self.model_class(**kwargs)
            self.session.add(new_record)
            await self.session.commit()
            await self.session.refresh(new_record)
            logger.debug(f"Created new {self.model_class.__name__} record with ID: {new_record.id}")
            return new_record
            
        except Exception as e:
            logger.error(f"Error creating {self.model_class.__name__}: {e}")
            await self.session.rollback()
            raise

    async def get_by_id(self, record_id: int) -> Optional[ModelType]:
        """Get a record by ID with automatic tenant filtering."""
        try:
            query = select(self.model_class).where(self.model_class.id == record_id)
            
            # Add tenant filtering if the model supports it
            if hasattr(self.model_class, 'tenant_id'):
                query = query.where(self.model_class.tenant_id == self._get_tenant_id())
            
            result = await self.session.execute(query)
            record = result.scalar_one_or_none()
            
            if record:
                logger.debug(f"Retrieved {self.model_class.__name__} record with ID: {record_id}")
            else:
                logger.debug(f"No {self.model_class.__name__} record found with ID: {record_id}")
                
            return record
            
        except Exception as e:
            logger.error(f"Error retrieving {self.model_class.__name__} by ID {record_id}: {e}")
            raise

    async def update(self, record_id: int, **kwargs) -> Optional[ModelType]:
        """Update an existing record with automatic tenant filtering."""
        try:
            record = await self.get_by_id(record_id)
            if not record:
                logger.debug(f"No {self.model_class.__name__} record found for update with ID: {record_id}")
                return None
            
            # Update fields
            for key, value in kwargs.items():
                if hasattr(record, key):
                    setattr(record, key, value)
            
            # Update timestamp if the model supports it
            if hasattr(record, 'updated_at'):
                record.updated_at = datetime.utcnow()
            
            await self.session.commit()
            await self.session.refresh(record)
            logger.debug(f"Updated {self.model_class.__name__} record with ID: {record_id}")
            return record
            
        except Exception as e:
            logger.error(f"Error updating {self.model_class.__name__} with ID {record_id}: {e}")
            await self.session.rollback()
            raise

    async def delete(self, record_id: int) -> bool:
        """Delete a record by ID with automatic tenant filtering."""
        try:
            record = await self.get_by_id(record_id)
            if not record:
                logger.debug(f"No {self.model_class.__name__} record found for deletion with ID: {record_id}")
                return False
            
            await self.session.delete(record)
            await self.session.commit()
            logger.debug(f"Deleted {self.model_class.__name__} record with ID: {record_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting {self.model_class.__name__} with ID {record_id}: {e}")
            await self.session.rollback()
            raise

    async def list_records(
        self,
        filter_obj: Optional[BaseAPIFilter] = None,
        page_number: int = 0,
        size: int = 10,
        sort: Optional[List[str]] = None
    ) -> Pageable:
        """List records with pagination, filtering, and sorting with improved error handling."""
        try:
            # Build base query
            query = select(self.model_class)
            
            # Add tenant filtering if the model supports it
            if hasattr(self.model_class, 'tenant_id'):
                query = query.where(self.model_class.tenant_id == self._get_tenant_id())
            
            # Apply filters
            if filter_obj:
                query = self._apply_filters(query, filter_obj)
            
            # Apply sorting
            if sort:
                query = self._apply_sorting(query, sort)
            
            # Get total count
            count_query = select(func.count()).select_from(query.subquery())
            total_result = await self.session.execute(count_query)
            total_count = total_result.scalar_one()
            
            # Apply pagination
            offset = page_number * size
            query = query.offset(offset).limit(size)
            
            # Execute query
            result = await self.session.execute(query)
            records = result.scalars().all()
            
            logger.debug(f"Listed {len(records)} {self.model_class.__name__} records (page {page_number}, size {size})")
            
            return create_pageable_response(
                content=list(records),
                total_elements=total_count,
                page_number=page_number,
                size=size,
                sort=sort or []
            )
            
        except Exception as e:
            logger.error(f"Error listing {self.model_class.__name__} records: {e}")
            raise

    def _apply_filters(self, query, filter_obj: BaseAPIFilter):
        """Apply filter criteria to query with automatic tenant filtering."""
        try:
            # Apply base filters
            if filter_obj.id is not None:
                query = query.where(self.model_class.id == filter_obj.id)
            
            # Date range filters
            if filter_obj.created_at_from:
                if hasattr(self.model_class, 'created_at'):
                    query = query.where(self.model_class.created_at >= filter_obj.created_at_from)
            
            if filter_obj.created_at_to:
                if hasattr(self.model_class, 'created_at'):
                    query = query.where(self.model_class.created_at <= filter_obj.created_at_to)
            
            if filter_obj.updated_at_from:
                if hasattr(self.model_class, 'updated_at'):
                    query = query.where(self.model_class.updated_at >= filter_obj.updated_at_from)
            
            if filter_obj.updated_at_to:
                if hasattr(self.model_class, 'updated_at'):
                    query = query.where(self.model_class.updated_at <= filter_obj.updated_at_to)
            
            return query
            
        except Exception as e:
            logger.error(f"Error applying filters to {self.model_class.__name__}: {e}")
            raise

    def _apply_sorting(self, query, sort: List[str]):
        """Apply sorting criteria to query."""
        try:
            for sort_field in sort:
                if sort_field.startswith('-'):
                    # Descending sort
                    field_name = sort_field[1:]
                    if hasattr(self.model_class, field_name):
                        query = query.order_by(desc(getattr(self.model_class, field_name)))
                else:
                    # Ascending sort
                    if hasattr(self.model_class, sort_field):
                        query = query.order_by(asc(getattr(self.model_class, sort_field)))
            
            return query
            
        except Exception as e:
            logger.error(f"Error applying sorting to {self.model_class.__name__}: {e}")
            raise

    async def get_stats(self) -> dict:
        """Get basic statistics for the entity with automatic tenant filtering."""
        try:
            query = select(func.count(self.model_class.id))
            
            # Add tenant filtering if the model supports it
            if hasattr(self.model_class, 'tenant_id'):
                query = query.where(self.model_class.tenant_id == self._get_tenant_id())
            
            result = await self.session.execute(query)
            total_count = result.scalar_one()
            
            stats = {
                "total": total_count,
                "tenant_id": self._get_tenant_id()
            }
            
            logger.debug(f"Retrieved stats for {self.model_class.__name__}: {stats}")
            return stats
            
        except Exception as e:
            logger.error(f"Error getting stats for {self.model_class.__name__}: {e}")
            raise 