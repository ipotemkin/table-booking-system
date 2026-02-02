"""Booking Pydantic schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class BookingBase(BaseModel):
    """Base booking schema."""

    table_id: UUID
    booking_date: datetime
    guests_count: int = Field(..., gt=0)


class BookingCreate(BookingBase):
    """Schema for booking creation."""

    pass


class BookingUpdate(BaseModel):
    """Schema for booking update."""

    table_id: UUID | None = None
    booking_date: datetime | None = None
    guests_count: int | None = Field(None, gt=0)


class BookingResponse(BookingBase):
    """Schema for booking response."""

    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
