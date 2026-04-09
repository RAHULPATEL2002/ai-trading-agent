"""Data models and Pydantic schemas for API requests/responses."""

from pydantic import BaseModel, Field
from typing import Optional


# Base schemas can be extended for specific domains
class BaseSchema(BaseModel):
    """Base schema with common configuration."""
    
    class Config:
        """Pydantic config."""
        from_attributes = True
        populate_by_name = True


class PaginationParams(BaseModel):
    """Common pagination parameters."""
    
    skip: int = Field(
        default=0,
        ge=0,
        description="Number of items to skip"
    )
    limit: int = Field(
        default=10,
        ge=1,
        le=100,
        description="Number of items to return"
    )


class ErrorResponse(BaseModel):
    """Standard error response."""
    
    message: str = Field(..., description="Error message")
    detail: Optional[str] = Field(
        default=None,
        description="Additional error details"
    )
    status_code: int = Field(..., description="HTTP status code")
