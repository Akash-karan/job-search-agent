from __future__ import annotations

import re
from datetime import datetime, timedelta

from .models import Job

ROLE_RE = re.compile(r"\b(product designer|ui designer|ux designer|ui/ux designer|ui ux designer)\b", re.I)
CITY_RE = re.compile(r"\b(bengaluru|bangalore|hyderabad)\b", re.I)
REMOTE_INDIA_RE = re.compile(r"\bremote\b.*\bindia\b|\bindia\b.*\bremote\b", re.I)


def is_matching_job(job: Job, now: datetime, lookback_days: int, include_remote_india: bool) -> bool:
    if not ROLE_RE.search(job.role_title or ""):
        return False

    location = job.location or ""
    has_target_city = bool(CITY_RE.search(location))
    has_remote_india = bool(REMOTE_INDIA_RE.search(location))
    if not has_target_city and not (include_remote_india and has_remote_india):
        return False

    if job.posted_date and job.posted_date < now - timedelta(days=lookback_days):
        return False

    if job.experience_years is not None and not (1 <= job.experience_years <= 3):
        return False

    if job.salary_lpa is not None and job.salary_lpa <= 6:
        return False

    return True


def add_missing_data_flags(job: Job) -> Job:
    flags = list(job.flags)
    if job.experience_years is None:
        flags.append("experience unspecified")
    if job.salary_lpa is None:
        flags.append("salary unspecified")
    if job.posted_date is None:
        flags.append("posted date unspecified")
    return job.with_flags(flags)
