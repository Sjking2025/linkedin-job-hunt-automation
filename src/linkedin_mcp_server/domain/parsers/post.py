"""Feed and content-search hiring post HTML parser and Markdown formatter.

Handles both LinkedIn's classic Ember feed cards (`feed-shared-update-v2`) and
SDUI feed/search cards (`feed-full-update`, `data-urn`), extracting full
multi-line post text, emails, apply links, hashtags, and Markdown formatting.
"""

import re
from urllib.parse import parse_qs, unquote, urlparse

from bs4 import BeautifulSoup, Tag

from linkedin_mcp_server.domain.models.post import HiringPostEntry, HiringPostsSection
from linkedin_mcp_server.domain.parsers.common import aria_hidden_text, soup, text

_PROMO_URN_PREFIXES = ("urn:li:sponsored", "urn:li:ad")
_ACTIVITY_URN_RE = re.compile(r"urn:li:(?:activity|ugcPost|share):(\d+)")
_PROFILE_HREF_RE = re.compile(r"(?:https?://(?:www\.)?linkedin\.com)?/(?:in|company)/[^/?#]+")
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_URL_RE = re.compile(r"https?://[^\s<>()\"']+")
_HASHTAG_RE = re.compile(r"(?:^|\s)(#[A-Za-z][A-Za-z0-9_]{1,50})")
_SEE_MORE_RE = re.compile(r"(?:\s*(?:\u2026|\.{3})?\s*(?:see\s+more|more))$", re.IGNORECASE)

_HIRING_SIGNAL_RE = re.compile(
    r"\b("
    r"hiring|we(?:'re|\s+are)\s+looking\s+for|looking\s+for|"
    r"open\s+(?:role|roles|position|positions)|job\s+opening|openings|"
    r"vacanc(?:y|ies)|join\s+our\s+team|seeking\s+(?:a|an)|"
    r"send\s+(?:your\s+)?(?:resume|cv)|share\s+(?:your\s+)?(?:resume|cv)|"
    r"drop\s+(?:your\s+)?(?:resume|cv)|mail\s+(?:your\s+)?(?:resume|cv)|"
    r"email\s+(?:your\s+)?(?:resume|cv)|apply\s+(?:here|now|at|via|today)|"
    r"internship\s+opportunity|referrals?"
    r")\b",
    re.IGNORECASE,
)


def parse_feed_posts(html: str, *, include_raw: bool = False) -> HiringPostsSection:
    """Parse LinkedIn feed or content-search HTML into HiringPostsSection."""
    s = soup(html)
    cards = _find_post_cards(s)
    entries: list[HiringPostEntry] = []
    seen_keys: set[str] = set()

    for card in cards:
        if _is_promotional_card(card):
            continue

        entry = _parse_single_card(card)
        if not entry.text:
            continue

        dedup_key = entry.activity_urn or entry.text[:160]
        if dedup_key in seen_keys:
            continue
        seen_keys.add(dedup_key)
        entries.append(entry)

    return HiringPostsSection(
        posts=entries,
        raw=html if include_raw else None,
    )


def format_post_markdown(entry: HiringPostEntry) -> str:
    """Format a HiringPostEntry as a complete, standalone Markdown block."""
    badge = (
        "Email-to-Apply Gem"
        if entry.has_email_apply
        else ("Hiring Post" if entry.is_hiring_post else "Post")
    )
    author_label = entry.author or "Unknown Author"
    lines: list[str] = [f"### [{badge}] {author_label}"]

    meta: list[str] = []
    if entry.author_headline:
        meta.append(f"- **Headline:** {entry.author_headline}")
    if entry.author_profile_url:
        meta.append(f"- **Author Profile:** {entry.author_profile_url}")
    if entry.posted_ago:
        meta.append(f"- **Posted:** {entry.posted_ago}")
    if entry.post_url:
        meta.append(f"- **Post URL:** {entry.post_url}")
    if entry.emails:
        meta.append(f"- **Email(s):** {', '.join(entry.emails)}")
    if entry.apply_urls:
        meta.append(f"- **Apply / External Link(s):** {', '.join(entry.apply_urls)}")
    if entry.matched_skills:
        meta.append(f"- **Matched Skills:** {', '.join(entry.matched_skills)}")

    if meta:
        lines.extend(meta)

    lines.append("")
    lines.append(entry.text or "")

    engagement: list[str] = []
    if entry.reactions:
        engagement.append(f"Reactions: {entry.reactions}")
    if entry.comments:
        engagement.append(f"Comments: {entry.comments}")
    if engagement:
        lines.append("")
        lines.append(f"_{' | '.join(engagement)}_")

    return "\n".join(lines).strip()


def format_digest_markdown(
    posts: list[HiringPostEntry],
    *,
    title: str = "LinkedIn Hiring Posts Digest",
    source_url: str | None = None,
    query: str | None = None,
) -> str:
    """Combine matched HiringPostEntry objects into a structured Markdown digest."""
    email_gems = [p for p in posts if p.has_email_apply]
    other_hiring = [p for p in posts if not p.has_email_apply]

    parts: list[str] = [f"# {title}", ""]
    if query:
        parts.append(f"- **Query:** `{query}`")
    if source_url:
        parts.append(f"- **Source URL:** {source_url}")
    parts.append(
        f"- **Matched Posts:** {len(posts)} "
        f"(**Email-to-Apply Gems:** {len(email_gems)}, "
        f"Other Hiring/Feed Posts: {len(other_hiring)})"
    )
    parts.append("")

    if email_gems:
        parts.append("## Email-to-Apply Gems")
        parts.append("")
        for post in email_gems:
            parts.append(post.markdown or format_post_markdown(post))
            parts.append("\n---\n")

    if other_hiring:
        parts.append("## Other Matching Posts")
        parts.append("")
        for post in other_hiring:
            parts.append(post.markdown or format_post_markdown(post))
            parts.append("\n---\n")

    if not posts:
        parts.append("_No matching posts found for the given filters._")

    return "\n".join(parts).strip() + "\n"


# ── Card discovery & extraction helpers ───────────────────────────────────────


def _find_post_cards(s: BeautifulSoup) -> list[Tag]:
    """Find top-level post card elements across Ember and SDUI layouts."""
    ember_cards = s.find_all(
        "div",
        class_=lambda c: c and "feed-shared-update-v2" in c,
    )
    if ember_cards:
        # Exclude nested reshares inside another feed-shared-update-v2
        return [
            card
            for card in ember_cards
            if card.find_parent("div", class_=lambda c: c and "feed-shared-update-v2" in c) is None
        ]

    sdui_cards = s.find_all(attrs={"data-view-name": "feed-full-update"})
    if sdui_cards:
        return list(sdui_cards)

    sdui_listitems = [
        el
        for el in s.find_all(attrs={"role": "listitem"})
        if el.find(attrs={"data-testid": "expandable-text-box"}) is not None
    ]
    if sdui_listitems:
        return sdui_listitems

    urn_cards = s.find_all(attrs={"data-urn": _ACTIVITY_URN_RE})
    if urn_cards:
        return list(urn_cards)

    return list(s.find_all(attrs={"role": "article"}))


def _is_promotional_card(card: Tag) -> bool:
    """Return True if the card looks like a sponsored/promoted ad."""
    urn = str(card.get("data-urn") or "")
    if urn.startswith(_PROMO_URN_PREFIXES):
        return True

    sub = card.find(
        "span",
        class_=lambda c: c and "update-components-actor__sub-description" in c,
    )
    sub_txt = (text(sub) or "").lower()
    if "promoted" in sub_txt:
        return True

    # SDUI promoted label check
    for sp in card.find_all("span", limit=12):
        if (text(sp) or "").strip().lower() == "promoted":
            return True
    return False


def _parse_single_card(card: Tag) -> HiringPostEntry:
    """Extract all structured fields and Markdown from a single post card."""
    activity_urn = _extract_activity_urn(card)
    author, author_headline, author_profile_url, posted_ago = _extract_actor_info(card)
    post_text = _extract_post_body(card)
    post_url = _extract_post_url(card, activity_urn)
    emails = _extract_emails(card, post_text or "")
    apply_urls = _extract_apply_urls(card, post_text or "")
    hashtags = _extract_hashtags(post_text or "")
    reactions, comments = _extract_engagement(card)

    combined_signal_text = " ".join(
        filter(None, [post_text, text(card.find(class_=lambda c: c and "article" in c))])
    )
    is_hiring = bool(_HIRING_SIGNAL_RE.search(combined_signal_text)) or bool(emails)
    has_email = bool(emails)

    entry = HiringPostEntry(
        author=author,
        author_headline=author_headline,
        author_profile_url=author_profile_url,
        posted_ago=posted_ago,
        post_url=post_url,
        activity_urn=activity_urn,
        text=post_text,
        emails=emails,
        apply_urls=apply_urls,
        hashtags=hashtags,
        is_hiring_post=is_hiring,
        has_email_apply=has_email,
        reactions=reactions,
        comments=comments,
    )
    entry.markdown = format_post_markdown(entry)
    return entry


def _extract_activity_urn(card: Tag) -> str | None:
    """Extract activity URN from data attributes or descendant links."""
    for attr in ("data-urn", "data-activity-urn", "data-view-tracking-scope"):
        val = card.get(attr)
        if val:
            m = _ACTIVITY_URN_RE.search(str(val))
            if m:
                return m.group(0)

    nested = card.find(attrs={"data-urn": _ACTIVITY_URN_RE})
    if nested:
        m = _ACTIVITY_URN_RE.search(str(nested.get("data-urn", "")))
        if m:
            return m.group(0)
    return None


def _extract_actor_info(
    card: Tag,
) -> tuple[str | None, str | None, str | None, str | None]:
    """Extract (author, headline, profile_url, posted_ago)."""
    author: str | None = None
    headline: str | None = None
    profile_url: str | None = None
    posted_ago: str | None = None

    actor_title = card.find(
        "span",
        class_=lambda c: c and "update-components-actor__title" in c,
    )
    if actor_title:
        author = aria_hidden_text(actor_title)

    actor_desc = card.find(
        "span",
        class_=lambda c: c and "update-components-actor__description" in c,
    )
    if actor_desc:
        headline = aria_hidden_text(actor_desc)

    sub_desc = card.find(
        "span",
        class_=lambda c: c and "update-components-actor__sub-description" in c,
    )
    if sub_desc:
        vh = sub_desc.find("span", class_="visually-hidden")
        raw_time = text(vh) if vh else aria_hidden_text(sub_desc)
        if raw_time:
            posted_ago = re.split(r"\s*[•·]\s*", raw_time)[0].strip()

    actor_link = card.find(
        "a",
        class_=lambda c: (
            c
            and (
                "update-components-actor__meta-link" in c
                or "update-components-actor__container-link" in c
            )
        ),
    )
    if not actor_link:
        actor_link = card.find("a", href=_PROFILE_HREF_RE)

    if actor_link:
        href = str(actor_link.get("href", "")).split("?")[0]
        if href.startswith("/"):
            href = f"https://www.linkedin.com{href}"
        if href:
            profile_url = href
        if not author:
            author = aria_hidden_text(actor_link)

    # Fallback for LinkedIn 2026 SDUI [role="listitem"] cards
    if not author or not posted_ago:
        header_lines = _extract_sdui_header_lines(card)
        for line in header_lines:
            if line.lower() in ("feed post", "follow", "join", "connect"):
                continue
            if re.match(r"^(?:now|\d+[mhdw]|\d+\s*mo)\s*•?$", line, re.IGNORECASE):
                if not posted_ago:
                    posted_ago = line.rstrip(" •").strip()
                continue
            if re.match(r"^[•·]\s*\d+(?:st|nd|rd|th)\+?$", line):
                continue
            if not author:
                author = re.sub(r"\s*[•·]\s*\d+(?:st|nd|rd|th)\+?$", "", line).strip()
            elif not headline and len(line) > 3 and line != author:
                headline = line

    return author, headline, profile_url, posted_ago


def _extract_sdui_header_lines(card: Tag) -> list[str]:
    """Read visible header lines in a card above the expandable post body."""
    body = card.find(attrs={"data-testid": "expandable-text-box"})
    body_text = text(body) or ""
    lines: list[str] = []
    for raw_line in card.get_text("\n", strip=True).splitlines():
        cleaned = raw_line.strip()
        if not cleaned:
            continue
        if body_text and cleaned in body_text and len(cleaned) > 25:
            break
        lines.append(cleaned)
        if len(lines) >= 8:
            break
    return lines


def _extract_post_body(card: Tag) -> str | None:
    """Extract full post text while preserving paragraph and line breaks."""
    body_el = (
        card.find("div", class_=lambda c: c and "update-components-update-v2__commentary" in c)
        or card.find("div", class_=lambda c: c and "update-components-text" in c)
        or card.find(attrs={"data-testid": "expandable-text-box"})
    )
    if body_el is None:
        return None

    # Parse a local copy so decomposing hidden spans doesn't affect link scanning
    local_soup = BeautifulSoup(str(body_el), "html.parser")
    for hidden in local_soup.find_all(class_="visually-hidden"):
        hidden.decompose()
    for btn in local_soup.find_all("button"):
        btn_txt = (btn.get_text() or "").strip().lower()
        if "more" in btn_txt or "see less" in btn_txt:
            btn.decompose()
    for br in local_soup.find_all("br"):
        br.replace_with("\n")
    for block in local_soup.find_all(["p", "li"]):
        block.append("\n")

    raw_text = local_soup.get_text()
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in raw_text.splitlines()]
    cleaned = "\n".join(lines)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
    cleaned = _SEE_MORE_RE.sub("", cleaned).strip()
    return cleaned or None


def _extract_post_url(card: Tag, activity_urn: str | None) -> str | None:
    """Find canonical LinkedIn post permalink or construct one from activity URN."""
    for link in card.find_all("a", href=True):
        href = str(link["href"])
        if "/feed/update/" in href or "/posts/" in href:
            clean = href.split("?")[0]
            return clean if clean.startswith("http") else f"https://www.linkedin.com{clean}"

    if activity_urn:
        return f"https://www.linkedin.com/feed/update/{activity_urn}/"
    return None


def _extract_emails(card: Tag, post_text: str) -> list[str]:
    """Extract deduplicated email addresses from mailto links and post text."""
    seen: set[str] = set()
    emails: list[str] = []

    def _add(addr: str) -> None:
        cleaned = addr.strip().strip(".,;:()[]<>\"'").lower()
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            emails.append(cleaned)

    for link in card.find_all("a", href=True):
        href = str(link["href"])
        if href.lower().startswith("mailto:"):
            addr = href[7:].split("?")[0]
            if _EMAIL_RE.fullmatch(addr.strip()):
                _add(addr)

    for match in _EMAIL_RE.findall(post_text):
        _add(match)

    return emails


def _extract_apply_urls(card: Tag, post_text: str = "") -> list[str]:
    """Extract external apply links and LinkedIn job links from anchors and text."""
    seen: set[str] = set()
    urls: list[str] = []

    def _consider(raw_url: str) -> None:
        cleaned = raw_url.strip().rstrip(".,;:!?)]")
        if not cleaned or cleaned.startswith("#") or cleaned.lower().startswith("mailto:"):
            return

        resolved = _unwrap_linkedin_redirect(cleaned)
        if resolved.startswith("/"):
            resolved = f"https://www.linkedin.com{resolved}"

        parsed = urlparse(resolved)
        if parsed.scheme not in ("http", "https"):
            return

        host = parsed.netloc.lower()
        is_linkedin_job = "linkedin.com" in host and "/jobs/view/" in parsed.path
        is_external = "linkedin.com" not in host and "licdn.com" not in host

        if (is_external or is_linkedin_job) and resolved not in seen:
            seen.add(resolved)
            urls.append(resolved)

    for link in card.find_all("a", href=True):
        _consider(str(link["href"]))

    for match in _URL_RE.findall(post_text):
        _consider(match)

    return urls


def _unwrap_linkedin_redirect(url: str) -> str:
    """Unwrap LinkedIn redirect / safety-go wrapper URLs when present."""
    if "linkedin.com/redir/redirect" in url or "linkedin.com/safety/go" in url:
        qs = parse_qs(urlparse(url).query)
        target = qs.get("url")
        if target:
            return unquote(target[0])
    return url


def _extract_hashtags(post_text: str) -> list[str]:
    """Extract unique hashtags preserving appearance order."""
    seen: set[str] = set()
    tags: list[str] = []
    for match in _HASHTAG_RE.findall(post_text):
        key = match.lower()
        if key not in seen:
            seen.add(key)
            tags.append(match)
    return tags


def _extract_engagement(card: Tag) -> tuple[str | None, str | None]:
    """Extract reaction and comment counts if present."""
    reactions_el = card.find(
        "span",
        class_=lambda c: c and "social-details-social-counts__reactions-count" in c,
    )
    reactions = text(reactions_el)

    comments: str | None = None
    comments_btn = card.find(
        "button",
        attrs={"aria-label": lambda v: v and "comment" in v.lower()},
    )
    if comments_btn:
        span = comments_btn.find("span", attrs={"aria-hidden": "true"})
        comments = text(span) if span else None

    return reactions, comments
