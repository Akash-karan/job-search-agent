from __future__ import annotations

from dataclasses import dataclass

from .config import Settings

ROLES = ["Product Designer", "UI Designer", "UX Designer", "UI/UX Designer"]
LOCATIONS = ["Bengaluru", "Hyderabad"]


@dataclass(frozen=True)
class ActorRun:
    platform: str
    actor_id: str
    payload: dict
    search_role: str
    search_location: str


def build_actor_runs(settings: Settings) -> list[ActorRun]:
    runs: list[ActorRun] = []
    for role in ROLES:
        for location in LOCATIONS:
            runs.append(
                ActorRun(
                    platform="LinkedIn",
                    actor_id=settings.linkedin_actor_id,
                    search_role=role,
                    search_location=location,
                    payload={
                        "keyword": role,
                        "keywords": role,
                        "location": location,
                        "datePosted": "week",
                        "maxItems": settings.max_items_per_run,
                    },
                )
            )
            runs.append(
                ActorRun(
                    platform="Wellfound",
                    actor_id=settings.wellfound_actor_id,
                    search_role=role,
                    search_location=location,
                    payload={
                        "roles": [_wellfound_role_slug(role)],
                        "location": [location],
                        "maxResults": settings.max_items_per_run,
                        "enrichDetail": False,
                    },
                )
            )
            runs.append(
                ActorRun(
                    platform="Peerlist",
                    actor_id=settings.peerlist_actor_id,
                    search_role=role,
                    search_location=location,
                    payload=_peerlist_web_scraper_input(role, location, settings.max_items_per_run),
                )
            )
    return runs


def _peerlist_web_scraper_input(role: str, location: str, max_items: int = 50) -> dict:
    role_slug = _peerlist_role_slug(role)
    city_slug = _peerlist_city_slug(location)
    return {
        "startUrls": [{"url": f"https://peerlist.io/jobs/role/{role_slug}/india/{city_slug}"}],
        "maxRequestsPerCrawl": 1,
        "maxCrawlDepth": 1,
        "pageFunction": """
async function pageFunction(context) {
  const {{ request, jQuery: $ }} = context;
  const jobs = [];
  $('[href*="/jobs/"]').each((_, el) => {
    const link = new URL($(el).attr('href'), request.loadedUrl).href;
    if (/\\/jobs\\/role(\\/|$)/.test(new URL(link).pathname)) return;
    if (/\\/_next\\//.test(link)) return;
    const container = $(el).closest('article, li, div');
    const raw = ($(el).text().trim() || container.text().trim()).replace(/\\s+/g, ' ');
    if (!raw) return;
    if (!/designer|design|ui|ux|product/i.test(raw)) return;

    const postedCompact = raw.match(/(\\d+)\\s*([hdw])\\s*ago/i);
    const postedDate = postedCompact
      ? `${{postedCompact[1]}} ${{postedCompact[2] === 'h' ? 'hours' : postedCompact[2] === 'w' ? 'weeks' : 'days'}} ago`
      : (raw.match(/today|yesterday/i)?.[0] || '');
    const beforeDate = raw.replace(/\\d+\\s*[hdw]\\s*ago.*$/i, '').trim();
    const titleParts = beforeDate.match(/^(.+?)\\s+at\\s+(.+)$/i);
    const title = titleParts ? titleParts[1].trim() : beforeDate;
    const companyFromText = titleParts ? titleParts[2].trim() : '';
    const companyFromUrl = (new URL(link).pathname.match(/\\/company\\/([^/]+)/)?.[1] || '').replace(/-/g, ' ');
    const experience = raw.match(/\\d+\\s*(?:-\\s*\\d+|\\+)?\\s*(?:years?|yrs?)/i)?.[0] || '';

    jobs.push({
      title,
      url: link,
      company: companyFromText || companyFromUrl,
      location: raw.includes('Hyderabad') ? 'Hyderabad' : (raw.includes('Bengaluru') || raw.includes('Bangalore') ? 'Bengaluru' : ''),
      postedDate,
      experience
    });
  });
  return jobs.slice(0, __MAX_ITEMS__);
}
""".strip().replace("__MAX_ITEMS__", str(max(1, max_items))).replace("{{", "{").replace("}}", "}"),
    }


def _wellfound_role_slug(role: str) -> str:
    role = role.lower()
    if "product" in role:
        return "product-designer"
    if "ux" in role and "ui" in role:
        return "ui-ux-designer"
    if "ux" in role:
        return "ux-designer"
    if "ui" in role:
        return "ui-designer"
    return "designer"


def _peerlist_role_slug(role: str) -> str:
    role = role.lower()
    if "product" in role:
        return "product-designer"
    if "ux" in role and "ui" in role:
        return "ui-ux-designer"
    if "ux" in role:
        return "ux-designer"
    if "ui" in role:
        return "ui-designer"
    return "designer"


def _peerlist_city_slug(location: str) -> str:
    normalized = location.lower()
    if normalized in {"bengaluru", "bangalore"}:
        return "bangalore"
    if normalized == "hyderabad":
        return "hyderabad"
    return normalized.replace(" ", "-")
