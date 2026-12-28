from datetime import datetime
from zoneinfo import ZoneInfo

# Use Indian Standard Time
INDIA_TIMEZONE = ZoneInfo("Asia/Kolkata")


def india_now():
    """
    Returns the current date and time in Indian Standard Time.
    """
    return datetime.now(INDIA_TIMEZONE)


def india_today():
    """
    Returns the current date in Indian Standard Time.
    """
    return india_now().date()