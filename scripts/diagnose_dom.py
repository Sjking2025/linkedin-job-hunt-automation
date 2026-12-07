"""Diagnostic script to inspect live LinkedIn 2026 post & job card HTML structure."""

import asyncio

from bs4 import BeautifulSoup

from linkedin_mcp_server.adapters.driven.env_config import EnvConfigAdapter
from linkedin_mcp_server.container import Container


async def main() -> None:
    config = EnvConfigAdapter().load()
    container = Container(config)
    try:
        for label, url in [
            ("FEED", "https://www.linkedin.com/feed/"),
            (
                "CONTENT_SEARCH",
                "https://www.linkedin.com/search/results/content/?keywords=React+hiring",
            ),
            ("JOBS_SEARCH", "https://www.linkedin.com/jobs/search/?keywords=react"),
        ]:
            content = await container.browser.extract_feed_html(
                url, scroll_steps=1, expand_posts=True
            )
            soup = BeautifulSoup(content.html, "html.parser")
            print(f"\n================ {label} ================")
            print(f"url={content.url} html_len={len(content.html)}")

            if label == "JOBS_SEARCH":
                links = [
                    a.get("href", "")
                    for a in soup.find_all("a", href=True)
                    if "/jobs/view/" in str(a.get("href", ""))
                ]
                print(f"job_view_links({len(links)}): {links[:5]}")
                continue

            cards = [
                el
                for el in soup.find_all(attrs={"role": "listitem"})
                if el.find(attrs={"data-testid": "expandable-text-box"})
            ]
            print(f"post_listitems_with_text_box={len(cards)}")
            if cards:
                card = cards[0]
                links = [
                    (a.get_text(" ", strip=True)[:40], str(a.get("href", ""))[:120])
                    for a in card.find_all("a", href=True)
                ]
                print(f"card[0] links({len(links)}): {links[:8]}")
                attrs_sample = [
                    (t.name, {k: v for k, v in t.attrs.items() if k != "class"})
                    for t in card.find_all(True)
                    if any(k.startswith("data-") or k == "aria-label" for k in t.attrs)
                ]
                print(f"card[0] data/aria attrs: {attrs_sample[:15]}")
                print("card[0] html[:2500]:")
                print(card.prettify()[:2500])
    finally:
        await container.browser.close()


if __name__ == "__main__":
    asyncio.run(main())
