from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict, field_serializer


class BaseView(BaseModel):
    """
    A base model for common fields shared across multiple models.
    
    Follows PAIG enterprise patterns with camelCase aliases for API consistency.

    Attributes:
        id (Optional[int]): The unique identifier of the resource.
        tenant_id (Optional[str]): The tenant identifier for multi-tenant isolation.
        created_at (Optional[datetime]): The creation time of the resource.
        updated_at (Optional[datetime]): The last update time of the resource.
    """
    id: Optional[int] = Field(None, description="The unique identifier of the resource")
    tenant_id: Optional[str] = Field(None, description="Tenant identifier for multi-tenant isolation", alias="tenantId")
    created_at: Optional[datetime] = Field(None, description="The creation time of the resource", alias="createTime")
    updated_at: Optional[datetime] = Field(None, description="The last update time of the resource", alias="updateTime")

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True
    )

    @field_serializer('created_at', 'updated_at')
    def serialize_timestamp(self, value: datetime) -> str:
        """Serialize datetime fields to PAIG standard format"""
        if value:
            return value.strftime('%Y-%m-%dT%H:%M:%S.%f%z')


class BaseAPIFilter(BaseModel):
    """
    A base filter for common fields shared across multiple filters.
    
    Follows PAIG enterprise patterns for consistent filtering capabilities.

    Attributes:
        id (Optional[int]): The unique identifier of the resource.
        tenant_id (Optional[str]): The tenant identifier for filtering.
        created_at_from (Optional[datetime]): Filter creation time from.
        created_at_to (Optional[datetime]): Filter creation time to.
        updated_at_from (Optional[datetime]): Filter update time from.
        updated_at_to (Optional[datetime]): Filter update time to.
        exact_match (Optional[bool]): Enable exact string matching.
        exclude_match (Optional[bool]): Enable exclusion matching.
    """
    id: Optional[int] = Field(None, description="The unique identifier of the resource")
    tenant_id: Optional[str] = Field(None, description="Tenant identifier for filtering", alias="tenantId")
    created_at_from: Optional[datetime] = Field(None, description="Filter creation time from", alias="createTimeFrom")
    created_at_to: Optional[datetime] = Field(None, description="Filter creation time to", alias="createTimeTo")
    updated_at_from: Optional[datetime] = Field(None, description="Filter update time from", alias="updateTimeFrom")
    updated_at_to: Optional[datetime] = Field(None, description="Filter update time to", alias="updateTimeTo")
    exact_match: Optional[bool] = Field(False, description="Enable exact string matching", alias="exactMatch")
    exclude_match: Optional[bool] = Field(False, description="Enable exclusion matching", alias="excludeMatch")

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True
    ) 