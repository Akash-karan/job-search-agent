from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from .models import Job


@dataclass(frozen=True)
class Digest:
    subject: str
    body: str
    has_jobs: bool


def build_digest(jobs: list[Job], now: datetime) -> Digest:
    subject = f"Design Job Digest (Last 2 Days) - {now.date().isoformat()}"
    if not jobs:
        return Digest(subject=subject, body="No matching new jobs found.", has_jobs=False)

    recent_cutoff = now - timedelta(hours=24)
    new_jobs = [job for job in jobs if job.posted_date and job.posted_date >= recent_cutoff]
    week_jobs = [job for job in jobs if job not in new_jobs]

    lines: list[str] = []
    if new_jobs:
        lines.append("NEW (Posted <24hrs)")
        lines.extend(_format_jobs(new_jobs, start=1))
        lines.append("")
    if week_jobs:
        lines.append("THIS WEEK (1-7 days old or date unspecified)")
        lines.extend(_format_jobs(week_jobs, start=len(new_jobs) + 1))

    return Digest(subject=subject, body="\n".join(lines).strip(), has_jobs=True)


def _format_jobs(jobs: list[Job], start: int) -> list[str]:
    lines: list[str] = []
    for index, job in enumerate(jobs, start=start):
        lines.append(f"{index}. Company: {job.company_name or 'Not specified'}")
        lines.append(f"   Role: {job.role_title}")
        lines.append(f"   Link: {job.job_link or 'Not specified'}")
        lines.append(f"   Platform: {job.platform}")
        lines.append(f"   Website: {job.company_website or 'Not specified'}")
        lines.append(f"   Location: {job.location or 'Not specified'}")
        lines.append(f"   Experience: {job.experience or 'Not specified'}")
        lines.append(f"   Salary: {job.salary or 'Not specified'}")
        if job.flags:
            lines.append(f"   Notes: {', '.join(job.flags)}")
        lines.append("")
    return lines
