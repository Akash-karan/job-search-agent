from __future__ import annotations

import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from job_search_agent.config import EmailSettings, Settings
from job_search_agent.pipeline import run_pipeline
from job_search_agent.storage import History


class FixedSettings(Settings):
    def now(self) -> datetime:
        return datetime(2026, 6, 27, 10, 0, tzinfo=ZoneInfo("Asia/Kolkata"))


def settings() -> Settings:
    return FixedSettings(
        apify_token="",
        linkedin_actor_id="linkedin",
        wellfound_actor_id="wellfound",
        peerlist_actor_id="peerlist",
        email=EmailSettings("smtp.gmail.com", 587, "user", "pass", "from@example.com", "to@example.com"),
        timezone=ZoneInfo("Asia/Kolkata"),
        send_at_ist="09:30",
        lookback_days=7,
        run_cycle_days=2,
        include_remote_india=False,
        max_items_per_run=50,
        apify_timeout_seconds=600,
        data_dir=Path("data"),
    )


class PipelineTest(unittest.TestCase):
    def test_pipeline_keeps_unspecified_salary_and_experience(self) -> None:
        sample = [
            {
                "platform": "LinkedIn",
                "title": "Product Designer",
                "companyName": "Acme",
                "location": "Bengaluru",
                "postedDate": "2 hours ago",
                "url": "https://example.com/job/1",
            }
        ]

        result = run_pipeline(settings(), History(set()), sample_items=sample)

        self.assertEqual(len(result.jobs), 1)
        self.assertIn("salary unspecified", result.jobs[0].flags)
        self.assertIn("experience unspecified", result.jobs[0].flags)

    def test_pipeline_filters_low_salary_when_salary_is_present(self) -> None:
        sample = [
            {
                "platform": "LinkedIn",
                "title": "UX Designer",
                "companyName": "Acme",
                "location": "Hyderabad",
                "postedDate": "1 day ago",
                "salary": "5 LPA",
                "experience": "2 years",
                "url": "https://example.com/job/2",
            }
        ]

        result = run_pipeline(settings(), History(set()), sample_items=sample)

        self.assertEqual(result.jobs, [])

    def test_pipeline_keeps_range_when_lower_experience_bound_matches(self) -> None:
        sample = [
            {
                "platform": "Wellfound",
                "title": "UI/UX Designer",
                "companyName": "Acme",
                "location": "Hyderabad",
                "postedDate": "1 day ago",
                "salary": "8-12 LPA",
                "experience": "2-4 years",
                "url": "https://example.com/job/range",
            }
        ]

        result = run_pipeline(settings(), History(set()), sample_items=sample)

        self.assertEqual(len(result.jobs), 1)
        self.assertEqual(result.jobs[0].experience_years, 2)

    def test_pipeline_removes_jobs_already_sent(self) -> None:
        sample = [
            {
                "platform": "LinkedIn",
                "title": "UI Designer",
                "companyName": "Acme",
                "location": "Bengaluru",
                "postedDate": "today",
                "salary": "8 LPA",
                "experience": "1-3 years",
                "url": "https://example.com/job/3",
            }
        ]

        result = run_pipeline(settings(), History({"https://example.com/job/3"}), sample_items=sample)

        self.assertEqual(result.jobs, [])


if __name__ == "__main__":
    unittest.main()
