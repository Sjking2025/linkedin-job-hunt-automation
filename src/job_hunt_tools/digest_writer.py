"""Daily Markdown digest generator from scored hiring posts."""

from datetime import date
from pathlib import Path
from typing import Any

from job_hunt_tools.fit_scorer import ScoredLead, score_posts
from job_hunt_tools.resume_parser import CandidateProfile


def render_daily_digest(
    leads: list[ScoredLead],
    profile: CandidateProfile,
    *,
    run_date: str | None = None,
    queries: list[str] | None = None,
) -> str:
    """Render scored leads into a categorized Markdown digest."""
    today = run_date or date.today().isoformat()
    accepted = [lead for lead in leads if not lead.rejected]
    rejected = [lead for lead in leads if lead.rejected]
    email_gems = [lead for lead in accepted if lead.emails]
    link_roles = [lead for lead in accepted if not lead.emails]

    lines: list[str] = [
        f"# LinkedIn Hiring Posts Digest — {today}",
        "",
        f"- **Candidate:** {profile.name} (`{profile.experience_level} | {profile.location}`)",
        f"- **Resume:** `{profile.resume_path}`",
        f"- **Total Scanned:** {len(leads)} | **Matched:** {len(accepted)} "
        f"(**Email Gems:** {len(email_gems)}, **Direct Links:** {len(link_roles)}) | "
        f"**Filtered Out:** {len(rejected)}",
    ]
    if queries:
        lines.append(f"- **Queries:** {', '.join(f'`{q}`' for q in queries)}")
    lines.extend(["", "---", "", "## 1. Email-to-Apply Gems", ""])

    if not email_gems:
        lines.append("_No email-to-apply matches in this run._\n")
    else:
        for idx, lead in enumerate(email_gems, 1):
            lines.extend(_format_lead_block(idx, lead))

    lines.extend(["## 2. Direct Apply-Link Roles", ""])
    if not link_roles:
        lines.append("_No direct-link matches in this run._\n")
    else:
        for idx, lead in enumerate(link_roles, 1):
            lines.extend(_format_lead_block(idx, lead))

    lines.extend(["## 3. Filtered Out (Audit Log)", ""])
    if not rejected:
        lines.append("_No posts filtered out._\n")
    else:
        for lead in rejected:
            lines.append(f"- **{lead.author}** — {lead.reject_reason} (`{lead.title[:60]}`)")

    return "\n".join(lines).rstrip() + "\n"


def build_and_write_digest(
    posts: list[dict[str, Any]],
    profile: CandidateProfile,
    *,
    output_path: Path | None = None,
    run_date: str | None = None,
    queries: list[str] | None = None,
) -> tuple[Path, list[ScoredLead]]:
    """Score posts, render Markdown digest, and write it to job_hunt/digests/."""
    today = run_date or date.today().isoformat()
    target = output_path or Path(f"job_hunt/digests/{today}_hiring_posts.md")
    target.parent.mkdir(parents=True, exist_ok=True)

    leads = score_posts(posts, profile)
    markdown = render_daily_digest(leads, profile, run_date=today, queries=queries)
    target.write_text(markdown, encoding="utf-8")
    return target, leads


def _format_lead_block(index: int, lead: ScoredLead) -> list[str]:
    block: list[str] = [
        f"### {index}. [{lead.tier} Fit — {lead.score}/100] {lead.title}",
        f"- **Author:** {lead.author}" + (f" ({lead.author_url})" if lead.author_url else ""),
    ]
    if lead.posted_ago:
        block.append(f"- **Posted:** {lead.posted_ago}")
    if lead.post_url:
        block.append(f"- **Post URL:** {lead.post_url}")
    if lead.emails:
        block.append(f"- **Email(s):** {', '.join(f'`{e}`' for e in lead.emails)}")
    if lead.apply_urls:
        block.append(f"- **Apply Link(s):** {', '.join(lead.apply_urls)}")
    if lead.matched_skills:
        block.append(f"- **Matched Skills:** {', '.join(lead.matched_skills)}")
    if lead.notes:
        block.append(f"- **Fit Signals:** {', '.join(lead.notes)}")

    block.extend(["", "```markdown", lead.text, "```", "", "---", ""])
    return block
