"""Unit tests for LinkedIn feed and hiring-post HTML parser and Markdown formatter."""

from linkedin_mcp_server.domain.parsers.post import (
    format_digest_markdown,
    parse_feed_posts,
)

EMBER_FEED_HTML = """
<main>
  <div class="feed-shared-update-v2" data-urn="urn:li:activity:7200000000000000001">
    <span class="update-components-actor__title">
      <span aria-hidden="true">Priya Nair</span>
    </span>
    <span class="update-components-actor__description">
      <span aria-hidden="true">Engineering Manager at AcmeAI</span>
    </span>
    <span class="update-components-actor__sub-description">
      <span class="visually-hidden">3h • Visible to anyone on or off LinkedIn</span>
      <span aria-hidden="true">3h •</span>
    </span>
    <a
      class="update-components-actor__meta-link"
      href="https://www.linkedin.com/in/priyanair?trk=feed"
    >Priya Nair</a>
    <div class="update-components-update-v2__commentary">
      <span>We are hiring a Python Backend Developer (0-2 yrs)!<br><br>
      Stack: FastAPI, PostgreSQL, Docker.<br>
      Send your resume/CV to <a href="mailto:careers@acmeai.io">careers@acmeai.io</a> or apply via
      <a href="https://www.linkedin.com/redir/redirect?url=https%3A%2F%2Facmeai.io%2Fapply">
        our portal
      </a>.
      <br>#hiring #python #backend</span>
      <button>…see more</button>
    </div>
    <span class="social-details-social-counts__reactions-count">42</span>
    <button aria-label="7 comments"><span aria-hidden="true">7</span></button>
  </div>

  <div class="feed-shared-update-v2" data-urn="urn:li:sponsoredUpdate:999">
    <span class="update-components-actor__sub-description">
      <span aria-hidden="true">Promoted</span>
    </span>
    <div class="update-components-update-v2__commentary">Buy our cloud credits today!</div>
  </div>

  <div class="feed-shared-update-v2" data-urn="urn:li:activity:7200000000000000002">
    <span class="update-components-actor__title">
      <span aria-hidden="true">Alex Chen</span>
    </span>
    <div class="update-components-update-v2__commentary">
      Had a great coffee chat at the developer conference today! #networking
    </div>
  </div>
</main>
"""

SDUI_FEED_HTML = """
<main>
  <div data-view-name="feed-full-update" data-urn="urn:li:activity:7200000000000000099">
    <a href="/in/rahul-sharma-dev/">Rahul Sharma</a>
    <span data-testid="expandable-text-box">
      <p>Looking for a Java Spring Boot intern for our fintech team.</p>
      <p>Drop your CV at jobs.fintech@example.org with subject "Java Intern".</p>
    </span>
  </div>
</main>
"""


def test_parse_ember_hiring_post_extracts_email_links_and_markdown():
    section = parse_feed_posts(EMBER_FEED_HTML)
    assert len(section.posts) == 2

    hiring_post = section.posts[0]
    assert hiring_post.author == "Priya Nair"
    assert hiring_post.author_headline == "Engineering Manager at AcmeAI"
    assert hiring_post.author_profile_url == "https://www.linkedin.com/in/priyanair"
    assert hiring_post.posted_ago == "3h"
    assert hiring_post.post_url == (
        "https://www.linkedin.com/feed/update/urn:li:activity:7200000000000000001/"
    )
    assert hiring_post.emails == ["careers@acmeai.io"]
    assert hiring_post.apply_urls == ["https://acmeai.io/apply"]
    assert hiring_post.hashtags == ["#hiring", "#python", "#backend"]
    assert hiring_post.is_hiring_post is True
    assert hiring_post.has_email_apply is True
    assert hiring_post.reactions == "42"
    assert hiring_post.comments == "7"
    assert "\n" in (hiring_post.text or "")
    assert "see more" not in (hiring_post.text or "").lower()
    assert "### [Email-to-Apply Gem] Priya Nair" in (hiring_post.markdown or "")
    assert "**Email(s):** careers@acmeai.io" in (hiring_post.markdown or "")

    non_hiring = section.posts[1]
    assert non_hiring.is_hiring_post is False
    assert non_hiring.has_email_apply is False


def test_parse_sdui_post_card():
    section = parse_feed_posts(SDUI_FEED_HTML)
    assert len(section.posts) == 1
    post = section.posts[0]
    assert post.author == "Rahul Sharma"
    assert post.emails == ["jobs.fintech@example.org"]
    assert post.is_hiring_post is True
    assert post.has_email_apply is True


def test_format_digest_markdown_prioritizes_email_gems():
    section = parse_feed_posts(EMBER_FEED_HTML)
    digest = format_digest_markdown(
        section.posts,
        title="Daily Hiring Digest",
        query="python",
    )
    assert "# Daily Hiring Digest" in digest
    assert "## Email-to-Apply Gems" in digest
    assert "Email-to-Apply Gems:** 1" in digest


LISTITEM_2026_HTML = """
<main>
  <div role="listitem">
    <h2><span>Feed post</span></h2>
    <a href="https://www.linkedin.com/in/recruiter-2026/"></a>
    <span>Recruiter 2026</span>
    <span>2h •</span>
    <span data-testid="expandable-text-box">
      We are hiring a React + TypeScript fresher!
      Send resume to hr@startup2026.dev or apply at
      <a href="https://www.linkedin.com/safety/go/?url=https%3A%2F%2Fstartup2026.dev%2Fjobs">link</a>
    </span>
  </div>
</main>
"""


def test_parse_2026_listitem_sdui_card_and_safety_go_link():
    section = parse_feed_posts(LISTITEM_2026_HTML)
    assert len(section.posts) == 1
    post = section.posts[0]
    assert post.author == "Recruiter 2026"
    assert post.author_profile_url == "https://www.linkedin.com/in/recruiter-2026/"
    assert post.posted_ago == "2h"
    assert post.emails == ["hr@startup2026.dev"]
    assert post.apply_urls == ["https://startup2026.dev/jobs"]
    assert post.has_email_apply is True
