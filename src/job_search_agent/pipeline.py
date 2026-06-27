from __future__ import annotations

from collections.abc import Iterable
import sys

from .apify_client import ApifyClient
from .config import Settings
from .filters import add_missing_data_flags, is_matching_job
from .models import Job, PipelineResult
from .normalize import normalize_item
from .sources import build_actor_runs
from .storage import History


def run_pipeline(
    settings: Settings,
    history: History,
    sample_items: list[dict] | None = None,
    smoke_test: bool = False,
    show_progress: bool = False,
) -> PipelineResult:
    now = settings.now()
    raw_items: list[tuple[str, dict]] = []

    if sample_items is not None:
        raw_items = [(item.get("platform", "sample"), item) for item in sample_items]
    else:
        settings.validate_apify()
        client = ApifyClient(settings.apify_token, timeout_seconds=settings.apify_timeout_seconds)
        actor_runs = build_actor_runs(settings)
        if smoke_test:
            actor_runs = _smoke_test_runs(actor_runs)
        for index, run in enumerate(actor_runs, start=1):
            if show_progress:
                print(
                    f"[{index}/{len(actor_runs)}] {run.platform}: {run.search_role} in {run.search_location}",
                    file=sys.stderr,
                    flush=True,
                )
            try:
                items = client.run_actor_sync(run.actor_id, run.payload)
            except Exception as exc:
                print(
                    f"Skipping {run.platform} {run.search_role} in {run.search_location}: {exc}",
                    file=sys.stderr,
                    flush=True,
                )
                continue
            raw_items.extend((run.platform, _with_search_metadata(item, run.search_role, run.search_location)) for item in items)

    normalized = [
        job
        for job in (normalize_item(item, platform=platform, timezone=settings.timezone) for platform, item in raw_items)
        if job is not None
    ]

    filtered = [
        add_missing_data_flags(job)
        for job in normalized
        if is_matching_job(
            job,
            now=now,
            lookback_days=settings.lookback_days,
            include_remote_india=settings.include_remote_india,
        )
    ]

    deduped = _dedupe(filtered)
    unsent = [job for job in deduped if not history.was_sent(job)]
    sorted_jobs = sorted(
        unsent,
        key=lambda job: (
            job.posted_date is not None,
            job.posted_date or now.replace(year=1970),
        ),
        reverse=True,
    )

    return PipelineResult(
        jobs=sorted_jobs,
        raw_count=len(raw_items),
        normalized_count=len(normalized),
        filtered_count=len(filtered),
        generated_at=now,
    )


def _dedupe(jobs: Iterable[Job]) -> list[Job]:
    seen: set[str] = set()
    deduped: list[Job] = []
    for job in jobs:
        if job.dedupe_key in seen:
            continue
        seen.add(job.dedupe_key)
        deduped.append(job)
    return deduped


def _with_search_metadata(item: dict, role: str, location: str) -> dict:
    enriched = dict(item)
    enriched["_search_role"] = role
    enriched["_search_location"] = location
    return enriched


def _smoke_test_runs(actor_runs):
    selected = []
    seen_platforms = set()
    for run in actor_runs:
        if run.platform in seen_platforms:
            continue
        selected.append(run)
        seen_platforms.add(run.platform)
    return selected
