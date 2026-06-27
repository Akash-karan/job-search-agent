from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class Job:
    company_name: str
    role_title: str
    job_link: str
    platform: str
    company_website: str
    posted_date: datetime | None
    location: str
    experience: str
    salary: str
    experience_years: float | None
    salary_lpa: float | None
    flags: list[str]

    @property
    def dedupe_key(self) -> str:
        return "|".join(
            [
                _norm(self.company_name),
                _norm(self.role_title),
                _norm(self.platform),
            ]
        )

    @property
    def send_key(self) -> str:
        link = _norm(self.job_link)
        if link:
            return link
        return self.dedupe_key

    def to_json(self) -> dict[str, Any]:
        data = asdict(self)
        data["posted_date"] = self.posted_date.isoformat() if self.posted_date else None
        return data

    def with_flags(self, flags: list[str]) -> "Job":
        return replace(self, flags=sorted(set(flags)))


@dataclass(frozen=True)
class PipelineResult:
    jobs: list[Job]
    raw_count: int
    normalized_count: int
    filtered_count: int
    generated_at: datetime

    def to_json(self) -> dict[str, Any]:
        return {
            "generated_at": self.generated_at.isoformat(),
            "raw_count": self.raw_count,
            "normalized_count": self.normalized_count,
            "filtered_count": self.filtered_count,
            "jobs": [job.to_json() for job in self.jobs],
        }


def _norm(value: str) -> str:
    return " ".join((value or "").strip().lower().split())
