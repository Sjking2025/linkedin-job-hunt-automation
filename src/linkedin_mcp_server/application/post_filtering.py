"""Shared post filtering, skill matching, and Markdown digest assembly."""

import re
from dataclasses import asdict
from typing import Any

from linkedin_mcp_server.domain.models.post import HiringPostEntry, HiringPostsSection
from linkedin_mcp_server.domain.models.responses import HiringPostsResponse
from linkedin_mcp_server.domain.parsers import parse_section
from linkedin_mcp_server.domain.parsers.post import (
    format_digest_markdown,
    format_post_markdown,
)


def parse_and_filter_posts(
    html: str,
    *,
    entity_type: str,
    source_url: str,
    digest_title: str,
    query: str | None = None,
    hiring_only: bool = True,
    email_only: bool = False,
    keywords: str | None = None,
    skills_filter: str | None = None,
    max_results: int = 25,
    include_raw: bool = False,
) -> HiringPostsResponse:
    """Parse HTML into posts, apply hiring/email/skill filters, and build Markdown digest."""
    parsed = parse_section(
        "posts",
        html,
        entity_type=entity_type,
        include_raw=include_raw,
    )
    all_posts = parsed.posts if isinstance(parsed, HiringPostsSection) else []

    skills = _split_terms(skills_filter)
    keyword_terms = _split_terms(keywords) if keywords else []

    matched: list[HiringPostEntry] = []
    for entry in all_posts:
        if hiring_only and not entry.is_hiring_post:
            continue
        if email_only and not entry.has_email_apply:
            continue

        searchable = _build_searchable_text(entry)
        if keyword_terms and not any(_term_in_text(term, searchable) for term in keyword_terms):
            continue

        if skills:
            matched_skills = [skill for skill in skills if _term_in_text(skill, searchable)]
            if not matched_skills:
                continue
            entry.matched_skills = matched_skills
            entry.markdown = format_post_markdown(entry)

        matched.append(entry)

    # Prioritize posts with direct email-to-apply addresses, then skill match count
    matched.sort(
        key=lambda p: (p.has_email_apply, len(p.matched_skills), p.is_hiring_post),
        reverse=True,
    )

    capped = matched[: max(1, min(max_results, 50))]
    email_count = sum(1 for p in capped if p.has_email_apply)
    digest = format_digest_markdown(
        capped,
        title=digest_title,
        source_url=source_url,
        query=query,
    )

    return HiringPostsResponse(
        url=source_url,
        query=query,
        total_scanned=len(all_posts),
        matched_count=len(capped),
        email_apply_count=email_count,
        posts=[_serialize_post(p) for p in capped],
        markdown_digest=digest,
    )


def _split_terms(value: str | None) -> list[str]:
    """Split a comma-separated filter string into deduplicated non-empty terms."""
    if not value:
        return []
    seen: set[str] = set()
    terms: list[str] = []
    for raw in value.split(","):
        cleaned = raw.strip()
        key = cleaned.lower()
        if cleaned and key not in seen:
            seen.add(key)
            terms.append(cleaned)
    return terms


def _build_searchable_text(entry: HiringPostEntry) -> str:
    """Combine post fields used for keyword and skill matching."""
    return " ".join(
        filter(
            None,
            [
                entry.text,
                entry.author_headline,
                " ".join(entry.hashtags),
                " ".join(entry.emails),
            ],
        )
    )


def _term_in_text(term: str, haystack: str) -> bool:
    """Match a skill/keyword with word boundaries when alphanumeric."""
    escaped = re.escape(term)
    if re.fullmatch(r"[A-Za-z0-9_ ]+", term):
        return bool(re.search(rf"(?<!\w){escaped}(?!\w)", haystack, re.IGNORECASE))
    return term.lower() in haystack.lower()


def _serialize_post(entry: HiringPostEntry) -> dict[str, Any]:
    """Convert HiringPostEntry to JSON-friendly dict, omitting empty optional fields."""
    data = asdict(entry)
    return {k: v for k, v in data.items() if v is not None}
