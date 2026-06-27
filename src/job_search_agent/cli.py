from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .config import Settings
from .digest import build_digest
from .emailer import send_email
from .pipeline import run_pipeline
from .scheduler import wait_until_send_time
from .storage import append_run_log, load_history, save_history


def load_env_file() -> None:
    try:
        from dotenv import load_dotenv
    except ModuleNotFoundError:
        return
    load_dotenv()


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the design job-search digest agent.")
    parser.add_argument("--dry-run", action="store_true", help="Print the digest and do not send email.")
    parser.add_argument("--skip-wait", action="store_true", help="Do not wait until the configured send time.")
    parser.add_argument(
        "--smoke-test",
        action="store_true",
        help="When calling Apify, run one role/location per platform instead of the full schedule.",
    )
    parser.add_argument(
        "--sample",
        type=Path,
        help="Load raw job items from a JSON file instead of calling Apify. Useful for local testing.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    load_env_file()
    args = parse_args(argv)
    settings = Settings.from_env()
    settings.data_dir.mkdir(parents=True, exist_ok=True)

    history = load_history(settings.history_path)
    sample_items = None
    if args.sample:
        with args.sample.open("r", encoding="utf-8") as handle:
            loaded = json.load(handle)
        if not isinstance(loaded, list):
            raise ValueError("--sample must point to a JSON array of raw job objects")
        sample_items = [item for item in loaded if isinstance(item, dict)]

    result = run_pipeline(
        settings=settings,
        history=history,
        sample_items=sample_items,
        smoke_test=args.smoke_test,
        show_progress=args.smoke_test or sample_items is None,
    )
    append_run_log(settings.runs_dir, result)

    digest = build_digest(result.jobs, settings.now())
    if args.dry_run:
        print(digest.subject)
        print()
        print(digest.body)
        return 0

    if not digest.has_jobs:
        print("No matching new jobs found; email not sent.")
        return 0

    if not args.skip_wait:
        wait_until_send_time(settings)

    send_email(settings.email, digest.subject, digest.body)
    history.mark_sent(result.jobs)
    save_history(settings.history_path, history)
    print(f"Sent digest with {len(result.jobs)} jobs to {settings.email.to_address}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
