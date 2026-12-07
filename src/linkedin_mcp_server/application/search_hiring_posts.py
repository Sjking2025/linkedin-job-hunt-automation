"""Search LinkedIn content posts for hiring and email-to-apply leads."""

import re
from urllib.parse import quote_plus

from linkedin_mcp_server.application.post_filtering import parse_and_filter_posts
from linkedin_mcp_server.domain.models.responses import HiringPostsResponse
from linkedin_mcp_server.ports.auth import AuthPort
from linkedin_mcp_server.ports.browser import BrowserPort

_DATE_POSTED_MAP = {
    "past_24_hours": "%22past-24h%22",
    "past_week": "%22past-week%22",
    "past_month": "%22past-month%22",
}

_SORT_MAP = {
    "date": "%22date_posted%22",
    "relevance": "%22relevance%22",
}

_HAS_BOOLEAN_OR_HIRING_RE = re.compile(r"\b(AND|OR|hiring)\b")


class SearchHiringPostsUseCase:
    """Search LinkedIn feed/content posts for hiring announcements and direct emails."""

    def __init__(self, browser: BrowserPort, auth: AuthPort, *, debug: bool = False):
        self._browser = browser
        self._auth = auth
        self._debug = debug

    async def execute(
        self,
        keywords: str,
        *,
        date_posted: str | None = "past_week",
        sort_by: str | None = "date",
        scroll_steps: int = 4,
        max_results: int = 25,
        hiring_only: bool = True,
        email_only: bool = False,
        include_hiring_terms: bool = True,
        skills_filter: str | None = None,
    ) -> HiringPostsResponse:
        await self._auth.ensure_authenticated()

        query = self._build_query(
            keywords=keywords,
            include_hiring_terms=include_hiring_terms,
            email_only=email_only,
        )
        search_url = self._build_search_url(
            query=query,
            date_posted=date_posted,
            sort_by=sort_by,
        )

        content = await self._browser.extract_feed_html(
            search_url,
            scroll_steps=scroll_steps,
            expand_posts=True,
        )

        return parse_and_filter_posts(
            content.html,
            entity_type="search_posts",
            source_url=search_url,
            digest_title=f"LinkedIn Hiring Posts: {keywords}",
            query=query,
            hiring_only=hiring_only,
            email_only=email_only,
            skills_filter=skills_filter,
            max_results=max_results,
            include_raw=self._debug,
        )

    @staticmethod
    def _build_query(
        *,
        keywords: str,
        include_hiring_terms: bool,
        email_only: bool,
    ) -> str:
        """Build a flat LinkedIn content search query focused on hiring posts."""
        cleaned = keywords.strip()
        if not include_hiring_terms or _HAS_BOOLEAN_OR_HIRING_RE.search(cleaned):
            return cleaned

        if email_only:
            return f"{cleaned} hiring resume"
        return f"{cleaned} hiring"

    @staticmethod
    def _build_search_url(
        *,
        query: str,
        date_posted: str | None = "past_week",
        sort_by: str | None = "date",
    ) -> str:
        """Construct LinkedIn content search URL with date and sort filters."""
        params = [f"keywords={quote_plus(query)}", "origin=FACETED_SEARCH"]

        if date_posted and date_posted in _DATE_POSTED_MAP:
            params.append(f"datePosted={_DATE_POSTED_MAP[date_posted]}")

        if sort_by and sort_by in _SORT_MAP:
            params.append(f"sortBy={_SORT_MAP[sort_by]}")

        return f"https://www.linkedin.com/search/results/content/?{'&'.join(params)}"
