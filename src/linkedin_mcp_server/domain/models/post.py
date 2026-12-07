"""Post and hiring-feed domain models."""

from dataclasses import dataclass, field


@dataclass
class HiringPostEntry:
    """A single LinkedIn post extracted from feed or content search."""

    author: str | None = None
    author_headline: str | None = None
    author_profile_url: str | None = None
    posted_ago: str | None = None
    post_url: str | None = None
    activity_urn: str | None = None
    text: str | None = None
    markdown: str | None = None
    emails: list[str] = field(default_factory=list)
    apply_urls: list[str] = field(default_factory=list)
    hashtags: list[str] = field(default_factory=list)
    matched_skills: list[str] = field(default_factory=list)
    is_hiring_post: bool = False
    has_email_apply: bool = False
    reactions: str | None = None
    comments: str | None = None


@dataclass
class HiringPostsSection:
    """Parsed collection of LinkedIn posts with hiring/email classification."""

    posts: list[HiringPostEntry] = field(default_factory=list)
    raw: str | None = None
