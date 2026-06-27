from __future__ import annotations

import time
from datetime import datetime

from .config import Settings


def wait_until_send_time(settings: Settings) -> None:
    hour_text, minute_text = settings.send_at_ist.split(":", maxsplit=1)
    now = settings.now()
    target = now.replace(hour=int(hour_text), minute=int(minute_text), second=0, microsecond=0)
    if now >= target:
        return
    time.sleep((target - now).total_seconds())
