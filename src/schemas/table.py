"""Table Pydantic schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class TableBase(BaseModel):
    """Base table schema."""

    number: int = Field(..., gt=0)
    capacity: int = Field(..., gt=0)


class TableCreate(TableBase):
    """Schema for table creation."""

    pass


class TableUpdate(BaseModel):
    """Schema for table update."""

    number: int | None = Field(None, gt=0)
    capacity: int | None = Field(None, gt=0)


class TableResponse(TableBase):
    """Schema for table response."""

    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
