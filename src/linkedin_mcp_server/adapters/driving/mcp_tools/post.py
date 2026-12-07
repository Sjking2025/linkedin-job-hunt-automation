"""Post and hiring-feed MCP tool registrations."""

from dataclasses import asdict
from typing import Any

from fastmcp import Context, FastMCP

from linkedin_mcp_server.adapters.driving.error_mapping import map_domain_error
from linkedin_mcp_server.application.get_feed_posts import GetFeedPostsUseCase
from linkedin_mcp_server.application.search_hiring_posts import SearchHiringPostsUseCase


def register_post_tools(
    mcp: FastMCP,
    search_hiring_posts_uc: SearchHiringPostsUseCase,
    get_feed_posts_uc: GetFeedPostsUseCase,
) -> None:
    """Register feed and hiring-post MCP tools."""

    @mcp.tool(
        name="search_hiring_posts",
        description=(
            "Search LinkedIn posts/feed content for hiring announcements, expanding "
            "'see more' text and returning complete post contents as Markdown plus "
            "extracted apply emails and links.\n\n"
            "Args:\n"
            "    keywords: Role or stack keywords (e.g., 'python backend', 'java developer')\n"
            "    date_posted: Filter by post age (past_24_hours, past_week, past_month). "
            "Default: past_week\n"
            "    sort_by: Sort order (date, relevance). Default: date\n"
            "    scroll_steps: Feed scroll iterations to load more posts (1-12, default 4)\n"
            "    max_results: Maximum matched posts to return (1-50, default 25)\n"
            "    hiring_only: Keep only posts with hiring/apply signals (default true)\n"
            "    email_only: Keep only posts containing a direct email address (default false)\n"
            "    include_hiring_terms: Auto-enrich query with hiring/resume terms (default true)\n"
            "    skills_filter: Comma-separated skills from your resume to match and rank "
            "(e.g., 'python,fastapi,postgresql,docker')"
        ),
    )
    async def search_hiring_posts(
        keywords: str,
        ctx: Context,
        date_posted: str | None = "past_week",
        sort_by: str | None = "date",
        scroll_steps: int = 4,
        max_results: int = 25,
        hiring_only: bool = True,
        email_only: bool = False,
        include_hiring_terms: bool = True,
        skills_filter: str | None = None,
    ) -> dict[str, Any]:
        try:
            result = await search_hiring_posts_uc.execute(
                keywords=keywords,
                date_posted=date_posted,
                sort_by=sort_by,
                scroll_steps=scroll_steps,
                max_results=max_results,
                hiring_only=hiring_only,
                email_only=email_only,
                include_hiring_terms=include_hiring_terms,
                skills_filter=skills_filter,
            )
            return asdict(result)
        except Exception as e:
            map_domain_error(e, "search_hiring_posts")

    @mcp.tool(
        name="get_feed_posts",
        description=(
            "Read posts from your authenticated LinkedIn home feed, expand truncated "
            "text, extract apply emails/links, filter for hiring posts matching your "
            "skills, and return complete Markdown.\n\n"
            "Args:\n"
            "    keywords: Optional comma-separated filter keywords (e.g., 'backend,java')\n"
            "    skills_filter: Comma-separated resume skills to match and rank\n"
            "    scroll_steps: Feed scroll iterations (1-12, default 5)\n"
            "    max_results: Maximum matched posts to return (1-50, default 25)\n"
            "    hiring_only: Keep only posts with hiring/apply signals (default true)\n"
            "    email_only: Keep only posts containing a direct email address (default false)"
        ),
    )
    async def get_feed_posts(
        ctx: Context,
        keywords: str | None = None,
        skills_filter: str | None = None,
        scroll_steps: int = 5,
        max_results: int = 25,
        hiring_only: bool = True,
        email_only: bool = False,
    ) -> dict[str, Any]:
        try:
            result = await get_feed_posts_uc.execute(
                keywords=keywords,
                skills_filter=skills_filter,
                scroll_steps=scroll_steps,
                max_results=max_results,
                hiring_only=hiring_only,
                email_only=email_only,
            )
            return asdict(result)
        except Exception as e:
            map_domain_error(e, "get_feed_posts")
