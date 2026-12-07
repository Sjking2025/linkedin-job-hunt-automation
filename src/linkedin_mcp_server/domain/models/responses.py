"""Response models — top-level containers returned by use cases."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ScrapeResponse:
    """Generic scrape response with URL and typed section data."""

    url: str
    sections: dict[str, Any] = field(default_factory=dict)
    unknown_sections: list[str] = field(default_factory=list)
    failed_sections: dict[str, str] = field(default_factory=dict)


@dataclass
class JobSearchResponse:
    """Job search response with extracted job IDs."""

    url: str
    sections: dict[str, Any] = field(default_factory=dict)
    job_ids: list[str] = field(default_factory=list)


@dataclass
class HiringPostsResponse:
    """Hiring post search / feed response with Markdown digest and extracted leads."""

    url: str
    query: str | None = None
    total_scanned: int = 0
    matched_count: int = 0
    email_apply_count: int = 0
    posts: list[dict[str, Any]] = field(default_factory=list)
    markdown_digest: str = ""


@dataclass
class SessionStatus:
    """Represents the status of a browser session."""

    is_valid: bool
    profile_path: str | None = None
    message: str = ""
