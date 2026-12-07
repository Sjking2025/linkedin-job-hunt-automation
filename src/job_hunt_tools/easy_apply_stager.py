"""Playwright Easy Apply & external ATS pre-fill staging helper."""

import json
from datetime import date
from pathlib import Path

from job_hunt_tools.resume_parser import CandidateProfile


def build_apply_payload(profile: CandidateProfile) -> dict[str, object]:
    """Build a structured, factual pre-fill payload for Playwright / browser subagent."""
    return {
        "generated_on": date.today().isoformat(),
        "resume_absolute_path": str(profile.resume_path.resolve()),
        "fields": {
            "full_name": profile.name,
            "email": profile.email,
            "phone": profile.phone,
            "location": profile.location,
            "linkedin_url": profile.linkedin_url,
            "github_url": profile.github_url,
            "portfolio_url": profile.portfolio_url,
            "graduation_year": profile.graduation_year,
            "experience_level": profile.experience_level,
            "skills": profile.skills,
            "short_summary": profile.short_summary,
            "why_this_role": profile.why_this_role,
        },
        "human_confirmation_required": {
            "always_confirm_before_submit": True,
            "open_fields_to_confirm": profile.to_confirm_fields,
        },
    }


def write_apply_staging_files(
    profile: CandidateProfile,
    *,
    output_dir: Path = Path("job_hunt/tailored"),
    run_date: str | None = None,
) -> tuple[Path, Path]:
    """Write JSON + Markdown Easy Apply staging guide for Playwright MCP."""
    today = run_date or date.today().isoformat()
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = build_apply_payload(profile)

    json_path = output_dir / f"{today}_easy_apply_prefill.json"
    md_path = output_dir / f"{today}_easy_apply_checklist.md"

    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    confirm_list = (
        "\n".join(f"- [ ] Confirm **{field}**" for field in profile.to_confirm_fields)
        or "- [ ] Confirm role-specific screening answers"
    )
    md_content = (
        f"# Playwright Easy Apply / ATS Pre-Fill — {today}\n\n"
        f"- **Resume File:** `{payload['resume_absolute_path']}`\n"
        f"- **Name:** {profile.name}\n"
        f"- **Email:** {profile.email} | **Phone:** {profile.phone}\n"
        f"- **LinkedIn:** {profile.linkedin_url}\n"
        f"- **GitHub:** {profile.github_url}\n"
        f"- **Portfolio:** {profile.portfolio_url}\n\n"
        "## Pre-Submit Human Review Gates\n"
        f"{confirm_list}\n"
        "- [ ] Verify target role/company and resume attachment before clicking Submit.\n"
    )
    md_path.write_text(md_content, encoding="utf-8")
    return json_path, md_path
