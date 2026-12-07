"""Scan the authenticated LinkedIn home feed for hiring posts."""

from linkedin_mcp_server.application.post_filtering import parse_and_filter_posts
from linkedin_mcp_server.domain.models.responses import HiringPostsResponse
from linkedin_mcp_server.ports.auth import AuthPort
from linkedin_mcp_server.ports.browser import BrowserPort

_FEED_URL = "https://www.linkedin.com/feed/"


class GetFeedPostsUseCase:
    """Fetch posts from the user's LinkedIn home feed and filter for hiring gems."""

    def __init__(self, browser: BrowserPort, auth: AuthPort, *, debug: bool = False):
        self._browser = browser
        self._auth = auth
        self._debug = debug

    async def execute(
        self,
        *,
        keywords: str | None = None,
        skills_filter: str | None = None,
        scroll_steps: int = 5,
        max_results: int = 25,
        hiring_only: bool = True,
        email_only: bool = False,
    ) -> HiringPostsResponse:
        await self._auth.ensure_authenticated()

        content = await self._browser.extract_feed_html(
            _FEED_URL,
            scroll_steps=scroll_steps,
            expand_posts=True,
        )

        return parse_and_filter_posts(
            content.html,
            entity_type="feed_posts",
            source_url=_FEED_URL,
            digest_title="LinkedIn Home Feed Hiring Posts",
            query=keywords,
            hiring_only=hiring_only,
            email_only=email_only,
            keywords=keywords,
            skills_filter=skills_filter,
            max_results=max_results,
            include_raw=self._debug,
        )
