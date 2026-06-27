from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


def _bool_env(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


def _int_env(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or not value.strip():
        return default
    return int(value)


@dataclass(frozen=True)
class EmailSettings:
    host: str
    port: int
    username: str
    password: str
    from_address: str
    to_address: str

    def validate(self) -> None:
        missing = [
            name
            for name, value in {
                "SMTP_HOST": self.host,
                "SMTP_USERNAME": self.username,
                "SMTP_PASSWORD": self.password,
                "EMAIL_FROM": self.from_address,
                "EMAIL_TO": self.to_address,
            }.items()
            if not value
        ]
        if missing:
            raise ValueError(f"Missing required email settings: {', '.join(missing)}")


@dataclass(frozen=True)
class Settings:
    apify_token: str
    linkedin_actor_id: str
    wellfound_actor_id: str
    peerlist_actor_id: str
    email: EmailSettings
    timezone: ZoneInfo
    send_at_ist: str
    lookback_days: int
    run_cycle_days: int
    include_remote_india: bool
    max_items_per_run: int
    apify_timeout_seconds: int
    data_dir: Path

    @classmethod
    def from_env(cls) -> "Settings":
        data_dir = Path(os.getenv("DATA_DIR", "data"))
        return cls(
            apify_token=os.getenv("APIFY_TOKEN", ""),
            linkedin_actor_id=os.getenv("LINKEDIN_ACTOR_ID", "bebity/linkedin-jobs-scraper"),
            wellfound_actor_id=os.getenv("WELLFOUND_ACTOR_ID", "blackfalcondata/wellfound-scraper"),
            peerlist_actor_id=os.getenv("PEERLIST_ACTOR_ID", "apify/web-scraper"),
            email=EmailSettings(
                host=os.getenv("SMTP_HOST", "smtp.gmail.com"),
                port=_int_env("SMTP_PORT", 587),
                username=os.getenv("SMTP_USERNAME", ""),
                password=os.getenv("SMTP_PASSWORD", ""),
                from_address=os.getenv("EMAIL_FROM", os.getenv("SMTP_USERNAME", "")),
                to_address=os.getenv("EMAIL_TO", ""),
            ),
            timezone=ZoneInfo(os.getenv("TIMEZONE", "Asia/Kolkata")),
            send_at_ist=os.getenv("SEND_AT_IST", "09:30"),
            lookback_days=_int_env("LOOKBACK_DAYS", 7),
            run_cycle_days=_int_env("RUN_CYCLE_DAYS", 2),
            include_remote_india=_bool_env("INCLUDE_REMOTE_INDIA", False),
            max_items_per_run=_int_env("MAX_ITEMS_PER_RUN", 50),
            apify_timeout_seconds=_int_env("APIFY_TIMEOUT_SECONDS", 600),
            data_dir=data_dir,
        )

    @property
    def history_path(self) -> Path:
        return self.data_dir / "history.json"

    @property
    def runs_dir(self) -> Path:
        return self.data_dir / "runs"

    def now(self) -> datetime:
        return datetime.now(self.timezone)

    def validate_apify(self) -> None:
        if not self.apify_token:
            raise ValueError("Missing APIFY_TOKEN. Set it in .env or use --sample for local testing.")
