"""Booking Pydantic schemas."""

from datetime import datetime, timedelta
from uuid import UUID

from pydantic import BaseModel, Field, field_validator, model_validator


class BookingBase(BaseModel):
    """Base booking schema."""

    table_id: UUID
    booking_date: datetime
    booking_end_date: datetime
    guests_count: int = Field(..., gt=0)

    @field_validator("booking_end_date")
    @classmethod
    def validate_end_date(cls, v: datetime, info) -> datetime:
        """Validate that end date is after start date."""
        if "booking_date" in info.data and v <= info.data["booking_date"]:
            raise ValueError("Booking end date must be after start date")
        return v


class BookingCreate(BaseModel):
    """Schema for booking creation."""

    table_id: UUID
    booking_date: datetime
    guests_count: int = Field(..., gt=0)
    duration_hours: float | None = Field(
        None, gt=0, description="Booking duration in hours"
    )
    booking_end_date: datetime | None = None

    @model_validator(mode="after")
    def set_end_date(self) -> "BookingCreate":
        """Set end date from duration if not provided."""
        if self.booking_end_date is None:
            if self.duration_hours:
                self.booking_end_date = self.booking_date + timedelta(
                    hours=self.duration_hours
                )
            else:
                # Default to 2 hours
                self.booking_end_date = self.booking_date + timedelta(hours=2)
        # Validate that end date is after start date
        if self.booking_end_date <= self.booking_date:
            raise ValueError("Booking end date must be after start date")
        return self


class BookingUpdate(BaseModel):
    """Schema for booking update."""

    table_id: UUID | None = None
    booking_date: datetime | None = None
    booking_end_date: datetime | None = None
    duration_hours: float | None = Field(None, gt=0)
    guests_count: int | None = Field(None, gt=0)


class BookingResponse(BookingBase):
    """Schema for booking response."""

    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
