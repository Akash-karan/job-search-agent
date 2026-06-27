from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from .models import Job


def normalize_item(item: dict[str, Any], platform: str, timezone: ZoneInfo) -> Job | None:
    title = first_text(item, "title", "role", "roleTitle", "jobTitle", "position", "name")
    if not title:
        return None

    company = first_text(item, "company", "companyName", "company_name", "organization", "hiringOrganization")
    location = first_text(item, "location", "jobLocation", "city", "address", "locations", "_search_location")
    link = first_text(item, "url", "link", "jobUrl", "job_url", "applyUrl", "apply_link")
    website = first_text(item, "companyWebsite", "company_website", "companyUrl", "company_url", "website")
    posted_raw = first_text(item, "postedDate", "posted_date", "datePosted", "publishedAt", "createdAt", "postedAt", "age")
    experience = first_text(item, "experience", "experienceLevel", "yearsExperience", "seniority")
    salary = first_text(item, "salary", "salaryRange", "compensation", "pay")

    return Job(
        company_name=company,
        role_title=title,
        job_link=link,
        platform=platform,
        company_website=website,
        posted_date=parse_date(posted_raw, timezone),
        location=location,
        experience=experience,
        salary=salary,
        experience_years=parse_experience_years(experience),
        salary_lpa=parse_salary_lpa(salary),
        flags=[],
    )


def first_text(item: dict[str, Any], *keys: str) -> str:
    for key in keys:
        if key not in item:
            continue
        value = item[key]
        if isinstance(value, str):
            text = value.strip()
            if text:
                return text
        if isinstance(value, (int, float)):
            return str(value)
        if isinstance(value, list):
            values = [str(part).strip() for part in value if str(part).strip()]
            if values:
                return ", ".join(values)
        if isinstance(value, dict):
            nested = first_text(value, "name", "text", "localizedName", "addressLocality", "url")
            if nested:
                return nested
    return ""


def parse_date(value: str, timezone: ZoneInfo) -> datetime | None:
    if not value:
        return None

    text = value.strip().lower()
    now = datetime.now(timezone)
    if text in {"today", "just now", "now"}:
        return now
    if text == "yesterday":
        return now - timedelta(days=1)

    relative = re.search(r"(\d+)\s*(minute|hour|day|week|month)s?\s+ago", text)
    if relative:
        amount = int(relative.group(1))
        unit = relative.group(2)
        if unit == "minute":
            return now - timedelta(minutes=amount)
        if unit == "hour":
            return now - timedelta(hours=amount)
        if unit == "day":
            return now - timedelta(days=amount)
        if unit == "week":
            return now - timedelta(weeks=amount)
        if unit == "month":
            return now - timedelta(days=30 * amount)

    for candidate in [value, value.replace("Z", "+00:00")]:
        try:
            parsed = datetime.fromisoformat(candidate)
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone)
            return parsed.astimezone(timezone)
        except ValueError:
            pass
    return None


def parse_experience_years(value: str) -> float | None:
    if not value:
        return None
    text = value.lower()
    if any(marker in text for marker in ["fresher", "entry", "junior"]):
        return 1.0
    ranges = re.findall(r"(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)", text)
    if ranges:
        return float(ranges[0][0])
    matches = [float(match) for match in re.findall(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:year|yr|y)", text)]
    if matches:
        return min(matches)
    return None


def parse_salary_lpa(value: str) -> float | None:
    if not value:
        return None
    text = value.lower().replace(",", "")
    numbers = [float(match) for match in re.findall(r"(\d+(?:\.\d+)?)", text)]
    if not numbers:
        return None
    if any(unit in text for unit in ["lpa", "lac", "lakh", "lakhs"]):
        return max(numbers)
    if "₹" in text or "inr" in text or "rs" in text:
        annual = max(numbers)
        if annual >= 100000:
            return annual / 100000
    return None
