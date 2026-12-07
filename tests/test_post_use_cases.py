"""Unit tests for hiring-post use cases and MCP tool registration."""

from typing import Any

from linkedin_mcp_server.adapters.driving.mcp_server import create_mcp_server
from linkedin_mcp_server.application.get_feed_posts import GetFeedPostsUseCase
from linkedin_mcp_server.application.search_hiring_posts import SearchHiringPostsUseCase
from linkedin_mcp_server.container import Container
from linkedin_mcp_server.domain.value_objects import (
    AppConfig,
    BrowserConfig,
    PageContent,
    ServerConfig,
)
from linkedin_mcp_server.ports.auth import AuthPort
from linkedin_mcp_server.ports.browser import BrowserPort

MOCK_HTML = """
<main>
  <div class="feed-shared-update-v2" data-urn="urn:li:activity:111">
    <span class="update-components-actor__title"><span aria-hidden="true">Recruiter A</span></span>
    <div class="update-components-update-v2__commentary">
      We are hiring a Python &amp; FastAPI engineer. Send resume to jobs@alpha.dev
    </div>
  </div>
  <div class="feed-shared-update-v2" data-urn="urn:li:activity:222">
    <span class="update-components-actor__title"><span aria-hidden="true">Founder B</span></span>
    <div class="update-components-update-v2__commentary">
      We are hiring a Go + Kubernetes developer. Apply on our website https://beta.dev/jobs
    </div>
  </div>
  <div class="feed-shared-update-v2" data-urn="urn:li:activity:333">
    <span class="update-components-actor__title"><span aria-hidden="true">Friend C</span></span>
    <div class="update-components-update-v2__commentary">
      Happy Friday everyone! Enjoy the weekend.
    </div>
  </div>
</main>
"""


class FakeAuth(AuthPort):
    async def is_authenticated(self) -> bool:
        return True

    async def ensure_authenticated(self) -> None:
        return None

    def has_credentials(self) -> bool:
        return True

    async def login_interactive(self, warm_up: bool = True) -> bool:
        return True

    async def export_cookies(self) -> bool:
        return True

    async def import_cookies(self) -> bool:
        return True

    def clear_credentials(self) -> bool:
        return True

    def get_profile_path(self) -> str:
        return "/tmp/fake"


class FakeBrowser(BrowserPort):
    def __init__(self, html: str):
        self.html = html
        self.requested_urls: list[str] = []

    async def navigate(self, url: str, wait_until: str = "domcontentloaded") -> None:
        return None

    async def extract_page_html(self, url: str) -> PageContent:
        return PageContent(url=url, html=self.html)

    async def extract_overlay_html(self, url: str) -> PageContent:
        return PageContent(url=url, html="")

    async def extract_search_page_html(self, url: str) -> PageContent:
        return PageContent(url=url, html=self.html)

    async def extract_feed_html(
        self,
        url: str,
        *,
        scroll_steps: int = 4,
        expand_posts: bool = True,
    ) -> PageContent:
        self.requested_urls.append(url)
        return PageContent(url=url, html=self.html)

    async def extract_job_ids(self) -> list[str]:
        return []

    async def get_total_search_pages(self) -> int | None:
        return None

    async def get_current_url(self) -> str:
        return "https://www.linkedin.com/feed/"

    async def get_cookies(self, urls: list[str] | None = None) -> list[dict[str, Any]]:
        return []

    async def add_cookies(self, cookies: list[dict[str, Any]]) -> None:
        return None

    def is_alive(self) -> bool:
        return True

    async def close(self) -> None:
        return None


async def test_search_hiring_posts_filters_email_and_skills():
    browser = FakeBrowser(MOCK_HTML)
    uc = SearchHiringPostsUseCase(browser, FakeAuth())

    res = await uc.execute(
        keywords="python backend",
        date_posted="past_24_hours",
        sort_by="date",
        email_only=True,
        skills_filter="python,fastapi,docker",
    )

    assert len(browser.requested_urls) == 1
    url = browser.requested_urls[0]
    assert "linkedin.com/search/results/content/" in url
    assert "datePosted=%22past-24h%22" in url
    assert "sortBy=%22date_posted%22" in url

    assert res.total_scanned == 3
    assert res.matched_count == 1
    assert res.email_apply_count == 1
    assert res.posts[0]["emails"] == ["jobs@alpha.dev"]
    assert res.posts[0]["matched_skills"] == ["python", "fastapi"]
    assert "jobs@alpha.dev" in res.markdown_digest


async def test_get_feed_posts_filters_hiring_and_keywords():
    browser = FakeBrowser(MOCK_HTML)
    uc = GetFeedPostsUseCase(browser, FakeAuth())

    res = await uc.execute(keywords="kubernetes", hiring_only=True)

    assert browser.requested_urls == ["https://www.linkedin.com/feed/"]
    assert res.matched_count == 1
    assert res.posts[0]["author"] == "Founder B"
    assert res.posts[0]["apply_urls"] == ["https://beta.dev/jobs"]


async def test_mcp_server_registers_new_post_tools():
    config = AppConfig(
        browser=BrowserConfig(),
        server=ServerConfig(),
    )
    container = Container(config)
    mcp = create_mcp_server(container)
    tools = await mcp.list_tools()
    tool_names = {tool.name for tool in tools}
    assert "search_hiring_posts" in tool_names
    assert "get_feed_posts" in tool_names
