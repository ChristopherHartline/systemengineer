"""DateTime utilities for the system with EST timezone support"""

from datetime import datetime
import pytz
from typing import Optional


# EST timezone
EST = pytz.timezone('US/Eastern')


def get_current_datetime(timezone: Optional[pytz.tzinfo.BaseTzInfo] = None) -> datetime:
    """
    Get current datetime in specified timezone (defaults to EST)

    Args:
        timezone: pytz timezone object, defaults to EST

    Returns:
        Current datetime in specified timezone
    """
    if timezone is None:
        timezone = EST
    return datetime.now(timezone)


def get_current_month() -> int:
    """
    Get current month (1-12) in EST timezone

    Returns:
        Month number (1 = January, 12 = December)
    """
    return get_current_datetime().month


def get_current_month_name(short: bool = False) -> str:
    """
    Get current month name in EST timezone

    Args:
        short: If True, return 3-letter abbreviation (e.g., 'Jan')

    Returns:
        Month name (e.g., 'January' or 'Jan')
    """
    dt = get_current_datetime()
    if short:
        return dt.strftime('%b')
    return dt.strftime('%B')


def format_datetime(dt: datetime, format_str: str = '%Y-%m-%d %H:%M:%S %Z') -> str:
    """
    Format datetime to string

    Args:
        dt: datetime object
        format_str: Format string (default: ISO format with timezone)

    Returns:
        Formatted datetime string
    """
    return dt.strftime(format_str)


def get_timestamp(for_filename: bool = False) -> str:
    """
    Get current timestamp string

    Args:
        for_filename: If True, return filename-safe format

    Returns:
        Timestamp string
    """
    dt = get_current_datetime()
    if for_filename:
        return dt.strftime('%Y%m%d_%H%M%S')
    return dt.isoformat()


def get_month_background_filename() -> str:
    """
    Get background image filename for current month

    Returns:
        Filename like '01-jan.jpg' or '12-dec.jpg'
    """
    month_num = get_current_month()
    month_abbrev = get_current_month_name(short=True).lower()
    return f"{month_num:02d}-{month_abbrev}.jpg"


# Month mapping for convenience
MONTH_NAMES = {
    1: 'january',
    2: 'february',
    3: 'march',
    4: 'april',
    5: 'may',
    6: 'june',
    7: 'july',
    8: 'august',
    9: 'september',
    10: 'october',
    11: 'november',
    12: 'december'
}

MONTH_ABBREV = {
    1: 'jan',
    2: 'feb',
    3: 'mar',
    4: 'apr',
    5: 'may',
    6: 'jun',
    7: 'jul',
    8: 'aug',
    9: 'sep',
    10: 'oct',
    11: 'nov',
    12: 'dec'
}


if __name__ == '__main__':
    # Test the utilities
    print(f"Current datetime (EST): {get_current_datetime()}")
    print(f"Current month: {get_current_month()}")
    print(f"Current month name: {get_current_month_name()}")
    print(f"Timestamp: {get_timestamp()}")
    print(f"Filename timestamp: {get_timestamp(for_filename=True)}")
    print(f"Background filename: {get_month_background_filename()}")
