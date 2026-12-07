"""Automated experience, location, visa, spam, and skill fit scorer."""

import re
from dataclasses import dataclass, field
from typing import Any

from job_hunt_tools.resume_parser import CandidateProfile

_SELF_PROMO_RE = re.compile(
    r"(#opentowork\b|i(?:'m|\s+am)\s+actively\s+looking|"
    r"looking\s+for\s+my\s+first\s+(?:role|full-time|job)|"
    r"please\s+comment\s+cfbr|open\s+to\s+new\s+opportunities:\s*senior)",
    re.IGNORECASE,
)

_SPAM_RED_FLAG_RE = re.compile(
    r"(service\s+charges?\s+applicable|contact\s+packs\s+start|"
    r"comment\s+your\s+email\s+address|registration\s+fee|"
    r"\bunpaid\s*\(\s*no\s+stipend\s*\)|stipend:\s*unpaid)",
    re.IGNORECASE,
)

_FOREIGN_RESTRICTION_RE = re.compile(
    r"(usa[-\s]+based\s+candidates\s+only|us[-\s]+based\s+candidates\s+only|"
    r"only\s+candidates\s+currently\s+residing\s+in\s+the\s+(?:united\s+states|usa)|"
    r"applications\s+from\s+(?:candidates\s+based\s+in\s+)?india\s+will\s+not\s+be\s+considered|"
    r"do\s+not\s+send\s+resume\s+if\s+you\s+are\s+from\s+india|"
    r"\b(?:only\s+gc|usc,\s*h-?4|opt\s*/\s*stem\s*opt|h1b\s+with\s+wage|w2\s+only|c2c\s+jobs)\b)",
    re.IGNORECASE,
)

_EXP_RANGE_RE = re.compile(
    r"(?:experience|exp\.?)?\s*[:\-\u2013]?\s*(\d{1,2})\s*(?:[-\u2013]|to)?\s*(\d{1,2})?\s*(\+)?\s*(?:years?|yrs?)\b",
    re.IGNORECASE,
)

_FRESHER_SIGNAL_RE = re.compile(
    r"\b(fresher|freshers|0\s*[-\u2013to]+\s*[12]\s*(?:years?|yrs?)|"
    r"2026\s*(?:batch|graduates?|pass-?outs?)|entry[-\s]?level|trainee|intern(?:ship)?|"
    r"recent\s+graduates?)\b",
    re.IGNORECASE,
)

_INDIA_LOCATION_RE = re.compile(
    r"\b(india|remote|work\s+from\s+home|wfh|chennai|coimbatore|bengaluru|bangalore|"
    r"hyderabad|pune|tamil\s+nadu|noida|mumbai|ahmedabad|pan\s+india)\b",
    re.IGNORECASE,
)


@dataclass
class ScoredLead:
    """Evaluation result for a discovered LinkedIn hiring post or job."""

    title: str
    author: str
    author_url: str | None
    post_url: str | None
    posted_ago: str | None
    text: str
    emails: list[str] = field(default_factory=list)
    apply_urls: list[str] = field(default_factory=list)
    matched_skills: list[str] = field(default_factory=list)
    score: int = 0
    tier: str = "Low"
    rejected: bool = False
    reject_reason: str | None = None
    notes: list[str] = field(default_factory=list)


def score_post(post: dict[str, Any], profile: CandidateProfile) -> ScoredLead:
    """Evaluate one post dict against CandidateProfile, filtering out mismatches/spam."""
    text = str(post.get("text") or "").strip()
    emails = list(post.get("emails") or [])
    apply_urls = list(post.get("applyUrls") or post.get("apply_urls") or [])
    author = _resolve_author(post)
    author_url = post.get("authorUrl") or post.get("author_profile_url")
    post_url = post.get("postUrl") or post.get("post_url")
    posted_ago = _resolve_posted_ago(post)
    title = _derive_title(text, author)

    base = ScoredLead(
        title=title,
        author=author,
        author_url=author_url,
        post_url=post_url,
        posted_ago=posted_ago,
        text=text,
        emails=emails,
        apply_urls=apply_urls,
    )

    reject_reason = _check_hard_filters(text, profile.max_experience_years)
    if reject_reason:
        base.rejected = True
        base.reject_reason = reject_reason
        return base

    matched_skills = _match_skills(text, profile.skills)
    matched_roles = _match_phrases(text, profile.target_roles)
    less_preferred = _match_phrases(text, profile.less_preferred_roles)
    if not matched_skills and not matched_roles and not less_preferred:
        base.rejected = True
        base.reject_reason = "No skill or target-role overlap with profile"
        return base

    score = 0
    notes: list[str] = []

    if _FRESHER_SIGNAL_RE.search(text):
        score += 25
        notes.append("Fresher/0-2 yr eligible")

    skill_pts = min(45, len(matched_skills) * 10 + (15 if matched_roles else 0))
    score += skill_pts
    if matched_roles:
        notes.append(f"Preferred role match ({', '.join(matched_roles[:3])})")

    if less_preferred and not matched_roles:
        score = max(0, score - 15)
        notes.append(f"Less preferred role ({', '.join(less_preferred[:2])})")

    if emails:
        score += 20
        notes.append("Email-to-Apply Gem")
    elif apply_urls:
        score += 5

    if _INDIA_LOCATION_RE.search(text):
        score += 10
        if re.search(
            r"\b(remote|chennai|bengaluru|bangalore|tamil\s+nadu|coimbatore)\b",
            text,
            re.IGNORECASE,
        ):
            notes.append("Preferred location match (Remote/Chennai/Bengaluru)")

    base.matched_skills = matched_skills or matched_roles
    base.score = min(100, score)
    base.tier = "High" if base.score >= 65 else ("Medium" if base.score >= 40 else "Low")
    base.notes = notes
    return base


def score_posts(posts: list[dict[str, Any]], profile: CandidateProfile) -> list[ScoredLead]:
    """Score, deduplicate, and rank a list of posts against CandidateProfile."""
    seen_sigs: set[str] = set()
    results: list[ScoredLead] = []

    for post in posts:
        text = str(post.get("text") or "").strip()
        if not text:
            continue
        sig = re.sub(r"\s+", " ", text[:180]).lower()
        if sig in seen_sigs:
            continue
        seen_sigs.add(sig)
        results.append(score_post(post, profile))

    results.sort(
        key=lambda lead: (
            not lead.rejected,
            bool(lead.emails),
            lead.score,
            len(lead.matched_skills),
        ),
        reverse=True,
    )
    return results


def _check_hard_filters(text: str, max_experience_years: int) -> str | None:
    """Return a rejection reason if post is self-promo, fee spam, US-only, or too senior."""
    if _SELF_PROMO_RE.search(text):
        return "Candidate #OpenToWork / self-promotion post"

    m_spam = _SPAM_RED_FLAG_RE.search(text)
    if m_spam:
        return f"Red flag ({m_spam.group(1).strip()})"

    m_foreign = _FOREIGN_RESTRICTION_RE.search(text)
    if m_foreign:
        return f"US-only / visa restricted ({m_foreign.group(1).strip()})"

    min_required = _extract_min_required_years(text)
    if (
        min_required is not None
        and min_required > max_experience_years
        and not re.search(r"\bfreshers?\s+(?:welcome|can\s+apply|eligible)\b", text, re.IGNORECASE)
    ):
        return f"Experience requirement too high ({min_required}+ yrs)"

    return None


def _extract_min_required_years(text: str) -> int | None:
    """Extract the minimum required years of experience if stated as a requirement."""
    min_years: list[int] = []
    for match in _EXP_RANGE_RE.finditer(text):
        ctx_start = max(0, match.start() - 35)
        context = text[ctx_start : match.end() + 15].lower()
        # Ignore unrelated durations like "6 months" or "4 years ago"
        if "ago" in context or "graduation" in context:
            continue
        start_yr = int(match.group(1))
        end_yr = int(match.group(2)) if match.group(2) else None
        is_plus = bool(match.group(3))
        if start_yr >= 20:
            continue
        if end_yr is not None or is_plus or "experience" in context or "exp" in context:
            min_years.append(start_yr)

    return min(min_years) if min_years else None


def _match_skills(text: str, skills: list[str]) -> list[str]:
    matched: list[str] = []
    seen_norm: set[str] = set()
    for skill in skills:
        escaped = re.escape(skill)
        pattern = rf"(?<!\w){escaped}(?!\w)" if re.fullmatch(r"[A-Za-z0-9_ ]+", skill) else escaped
        if re.search(pattern, text, re.IGNORECASE):
            norm = skill.lower().replace(".js", "")
            if norm not in seen_norm:
                seen_norm.add(norm)
                matched.append(skill)
    return matched


def _match_phrases(text: str, phrases: list[str]) -> list[str]:
    matched: list[str] = []
    seen: set[str] = set()
    for phrase in phrases:
        cleaned = phrase.strip()
        if not cleaned:
            continue
        escaped = re.escape(cleaned).replace(r"\ ", r"[\s-]+")
        if re.search(rf"(?<!\w){escaped}(?!\w)", text, re.IGNORECASE):
            key = cleaned.lower()
            if key not in seen:
                seen.add(key)
                matched.append(cleaned)
    return matched


def _resolve_author(post: dict[str, Any]) -> str:
    if post.get("author"):
        return str(post["author"]).strip()
    headers = post.get("headerLines") or []
    for line in headers:
        s = str(line).strip()
        if (
            s
            and s.lower() not in ("feed post", "follow", "join", "connect")
            and not re.match(r"^[•·]\s*\d+", s)
        ):
            return re.sub(r"\s*[•·]\s*\d+.*$", "", s).strip()
    return "Unknown Author"


def _resolve_posted_ago(post: dict[str, Any]) -> str | None:
    if post.get("posted_ago"):
        return str(post["posted_ago"]).strip()
    for line in post.get("headerLines") or []:
        s = str(line).strip()
        if re.match(r"^(?:now|\d+[mhdw]|\d+\s*mo)\s*•?$", s, re.IGNORECASE):
            return s.rstrip(" •").strip()
    return None


def _derive_title(text: str, author: str) -> str:
    first_line = next((ln.strip() for ln in text.splitlines() if ln.strip()), "")
    if first_line:
        return first_line[:95]
    return f"Hiring post by {author}"
