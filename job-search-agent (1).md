# Job Search Automation Agent — Spec

## Goal
Every two days at 9:30 AM IST, scrape new Product/UI/UX Designer job postings, filter them, and email a clean list to the user.

---

## 1. Search Criteria

| Filter | Value |
|---|---|
| Roles | Product Designer, UI Designer, UX Designer, UI/UX Designer |
| Experience | 1–3 years |
| Salary | > 6 LPA |
| Location | Bengaluru, Hyderabad |
| Posting age | ≤ 7 days (jobs <24hrs old shown first); run cycle covers last 2 days of new postings

## 2. Sources (via Apify)

| Platform | Apify Actor | Notes |
|---|---|---|
| LinkedIn | `bebity/linkedin-jobs-scraper` or `chronometrica/linkedin-jobs-scraper` | No login/cookies needed. Pass keyword + location + `datePosted: "week"`. |
| Wellfound | `blackfalcondata/wellfound-scraper` or `bovi/wellfound-jobs-scraper` | Use role + location filter. Mostly startup jobs — experience/salary fields may be partial. |
| Peerlist | Generic Apify **Web Scraper** / **Cheerio Scraper** actor | No dedicated Peerlist actor exists yet. Target `peerlist.io/jobs` search results page directly. |

> Note: Salary (LPA) and experience-years are often missing/unstructured on these platforms, especially Peerlist & Wellfound. The agent should: extract if present → else mark "Not specified" → still include the job (don't drop it) unless role/location clearly fails.

## 3. Pipeline Steps

```
1. SCHEDULE: Cron job on cloud VM — runs every 2 days at 09:00 AM IST (buffer before 9:30 send)
2. RUN APIFY ACTORS (one call per platform per role keyword)
   - Input: keywords, location (Bengaluru, Hyderabad), datePosted: "week"
   - Output: raw dataset (JSON) per actor run
3. NORMALIZE
   - Map each platform's fields to common schema:
     { company_name, role_title, job_link, platform, company_website,
       posted_date, location, experience, salary }
4. FILTER
   - role_title matches: /product designer|ui designer|ux designer|ui\/ux designer/i
   - location in [Bengaluru, Hyderabad] (include "Remote - India" only if explicitly asked later)
   - experience between 1–3 yrs (if mentioned) OR unspecified (flagged, kept)
   - salary > 6 LPA (if mentioned) OR unspecified (flagged, kept)
   - posted_date within last 7 days
5. ENRICH
   - company_website: derive from job posting page, or lookup via company name
     (fallback: Google "site:" search or Clearbit-style domain guess)
6. SORT
   - Jobs posted <24hrs → top of list
   - Then 24hrs–7 days, newest first
7. DEDUPE
   - Same company + same role title + same platform → keep one
8. BUILD EMAIL
   - Format per job: Company | Role | Job Link | Platform | Company Website
9. SEND EMAIL
   - Gmail SMTP (App Password) → user's inbox
   - Send time: 9:30 AM IST sharp, every 2 days
10. LOG
    - Save run output (CSV/JSON) for history/debugging (one log per 2-day cycle)
```

## 4. Email Format

**Subject:** Design Job Digest (Last 2 Days) — {{date}}

```
🔴 NEW (Posted <24hrs)
1. Company: ___        Role: ___
   Link: ___            Platform: ___
   Website: ___

🟡 THIS WEEK (1–7 days old)
2. Company: ___        Role: ___
   Link: ___            Platform: ___
   Website: ___
```

(Or as a simple table — company | role | link | platform | website)

## 5. Infra Requirements

- **Compute:** Oracle Cloud Free Tier VM (always-free, runs cron every 2 days)
- **Scraping:** Apify account + API token (pay-per-result, budget a monthly cap)
- **Email:** Gmail account + App Password, sent via SMTP (smtplib in Python or Nodemailer in Node)
- **Storage:** Simple local JSON/CSV file or SQLite to track sent jobs (avoid duplicate emails across runs)

## 6. Open Risks / Honest Notes

- LinkedIn/Wellfound actors are third-party (not official APIs) — they can break if the platform changes its site; expect occasional maintenance.
- Peerlist scraping has no maintained actor — may need a custom Cheerio/Playwright actor (slightly more setup).
- Salary/experience data is often missing on Wellfound/Peerlist — agent shouldn't silently drop jobs; flag "unspecified" instead.
- Apify usage = real cost (~$0.0015–$0.05 per job scraped depending on actor) — set a monthly spend cap in Apify console.

---
