from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from .models import Job, PipelineResult


@dataclass
class History:
    sent_keys: set[str]

    def was_sent(self, job: Job) -> bool:
        return job.send_key in self.sent_keys

    def mark_sent(self, jobs: list[Job]) -> None:
        self.sent_keys.update(job.send_key for job in jobs)


def load_history(path: Path) -> History:
    if not path.exists():
        return History(sent_keys=set())
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    sent = data.get("sent_keys", [])
    if not isinstance(sent, list):
        sent = []
    return History(sent_keys={str(key) for key in sent})


def save_history(path: Path, history: History) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump({"sent_keys": sorted(history.sent_keys)}, handle, indent=2)


def append_run_log(runs_dir: Path, result: PipelineResult) -> None:
    runs_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    path = runs_dir / f"run-{stamp}.json"
    with path.open("w", encoding="utf-8") as handle:
        json.dump(result.to_json(), handle, indent=2)
