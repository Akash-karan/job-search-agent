# Job Search Automation Agent

Python implementation of the digest described in `job-search-agent (1).md`.

It runs Apify actors for Product/UI/UX Designer roles in Bengaluru and Hyderabad, normalizes results, keeps jobs with unspecified salary/experience, deduplicates old sends, and emails a clean digest.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` with your Apify token and Gmail SMTP app password.

## Run

Dry-run without sending email:

```bash
python -m job_search_agent --dry-run --skip-wait
```

Fast live smoke test, one request per platform:

```bash
python -m job_search_agent --dry-run --skip-wait --smoke-test
```

Run the full pipeline:

```bash
python -m job_search_agent
```

The agent writes run logs to `data/runs/` and send history to `data/history.json`.

## Cron

On a VM set to any timezone, install the cron entry:

```bash
./scripts/install_cron.sh
```

This schedules the agent every two days at `09:00 Asia/Kolkata`. If scraping finishes before `09:30`, the agent waits and sends at `09:30 IST`. If scraping finishes late, it sends immediately.

On macOS, if `crontab` is blocked by permissions, use the included LaunchAgent:

```bash
mkdir -p ~/Library/LaunchAgents
cp launchd/com.demo-agent.job-search-agent.plist ~/Library/LaunchAgents/
launchctl bootstrap "gui/$(id -u)" ~/Library/LaunchAgents/com.demo-agent.job-search-agent.plist
```

## Notes

- Actor input schemas vary by third-party Apify actor. Defaults are in `.env.example`; adjust actor IDs or inputs in `src/job_search_agent/sources.py` if the selected actor needs different keys.
- Salary and experience are included when found, but missing values do not exclude a job.
- `Remote - India` is excluded by default, matching the spec.
