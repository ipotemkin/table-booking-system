"""Datetime utilities."""

from datetime import datetime

import pytz

from src.config import settings


def make_aware(dt: datetime) -> datetime:
    """Convert naive datetime to timezone-aware datetime.

    If datetime is already aware, returns it as is.
    If datetime is naive, assumes it's in the configured timezone.
    """
    if dt.tzinfo is None:
        tz = pytz.timezone(settings.timezone)
        return tz.localize(dt)
    return dt


def parse_datetime(
    date_str: str, format_str: str = "%Y-%m-%d %H:%M"
) -> datetime:
    """Parse datetime string and return timezone-aware datetime."""
    dt = datetime.strptime(date_str, format_str)
    return make_aware(dt)
