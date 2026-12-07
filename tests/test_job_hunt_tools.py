"""Unit tests for job_hunt_tools (resume parser, fit scorer, digest, email queue)."""

import json
from email.message import EmailMessage
from pathlib import Path

from pypdf import PdfWriter

from job_hunt_tools.digest_writer import build_and_write_digest
from job_hunt_tools.easy_apply_stager import build_apply_payload
from job_hunt_tools.email_queue import (
    compose_application_email,
    create_email_drafts_from_json,
    list_queued_emails,
    resolve_latest_eml_dir,
    select_indices,
    validate_application_email,
)
from job_hunt_tools.fit_scorer import score_posts
from job_hunt_tools.resume_parser import load_candidate_profile

_EXAMPLE_PROFILE = Path("job_hunt/candidate_profile.example.md")
_EXAMPLE_PREFS = Path("job_hunt/preferences.example.json")


def _make_dummy_pdf(target: Path) -> Path:
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    with target.open("wb") as handle:
        writer.write(handle)
    return target


def test_load_candidate_profile_parses_example_profile_and_summary(tmp_path: Path):
    dummy_pdf = _make_dummy_pdf(tmp_path / "resume.pdf")
    profile = load_candidate_profile(_EXAMPLE_PROFILE, dummy_pdf, _EXAMPLE_PREFS)
    assert profile.name == "Your Full Name"
    assert profile.email == "you@example.com"
    assert "Spring Boot" in profile.skills
    assert "React.js" in profile.skills or "React" in profile.skills
    assert profile.short_summary.startswith("2026 Computer Science graduate")
    assert "full-stack" in profile.why_this_role


def test_fit_scorer_drops_senior_us_spam_and_ranks_email_gems(tmp_path: Path):
    dummy_pdf = _make_dummy_pdf(tmp_path / "resume.pdf")
    profile = load_candidate_profile(_EXAMPLE_PROFILE, dummy_pdf, _EXAMPLE_PREFS)
    posts = [
        {
            "author": "Tech Co",
            "text": (
                "Hiring React + Spring Boot Freshers (0-2 yrs) in Chennai! "
                "Send resume to hr@techco.in"
            ),
            "emails": ["hr@techco.in"],
            "applyUrls": [],
        },
        {
            "author": "US Staffing",
            "text": "Hiring React Developer, 8+ years, C2C USA-based candidates only.",
            "emails": ["spam@usstaff.com"],
            "applyUrls": [],
        },
        {
            "author": "Fee Agency",
            "text": "Hiring Java Freshers! Service charges applicable. Email fee@agency.in",
            "emails": ["fee@agency.in"],
            "applyUrls": [],
        },
        {
            "author": "Job Seeker",
            "text": "#OpenToWork React & Node developer looking for my first job.",
            "emails": [],
            "applyUrls": [],
        },
        {
            "author": "TISH Labs",
            "text": "Hiring MERN Stack Intern, paid remote India, React + MongoDB + Node.js.",
            "emails": [],
            "applyUrls": ["https://tish.example/apply"],
        },
    ]

    leads = score_posts(posts, profile)
    accepted = [lead for lead in leads if not lead.rejected]
    rejected = [lead for lead in leads if lead.rejected]

    assert len(accepted) == 2
    assert accepted[0].author == "Tech Co"
    assert accepted[0].emails == ["hr@techco.in"]
    assert accepted[0].tier == "High"
    assert accepted[1].author == "TISH Labs"
    assert len(rejected) == 3


def test_build_and_write_digest_and_apply_payload(tmp_path: Path):
    dummy_pdf = _make_dummy_pdf(tmp_path / "resume.pdf")
    profile = load_candidate_profile(_EXAMPLE_PROFILE, dummy_pdf, _EXAMPLE_PREFS)
    posts = [
        {
            "author": "Bluestone",
            "text": "Hiring Full Stack AI Engineer, freshers welcome, React + Python. hello@b.dev",
            "emails": ["hello@b.dev"],
            "applyUrls": [],
        }
    ]
    out_file = tmp_path / "digest.md"
    written_path, leads = build_and_write_digest(
        posts,
        profile,
        output_path=out_file,
        run_date="2026-12-03",
    )
    content = written_path.read_text(encoding="utf-8")
    assert "# LinkedIn Hiring Posts Digest — 2026-12-03" in content
    assert "hello@b.dev" in content
    assert len(leads) == 1

    payload = build_apply_payload(profile)
    assert payload["fields"]["email"] == "you@example.com"
    assert payload["fields"]["short_summary"] == profile.short_summary
    assert payload["human_confirmation_required"]["always_confirm_before_submit"] is True


def test_email_queue_list_and_duplicate_guard(tmp_path: Path):
    eml_dir = tmp_path / "eml"
    eml_dir.mkdir()
    sent_log = tmp_path / "sent_log.json"

    for i, addr in enumerate(("a@example.com", "b@example.com"), 1):
        msg = EmailMessage()
        msg["To"] = addr
        msg["Subject"] = f"Application {i}"
        msg.set_content("Hello team")
        msg.add_attachment(b"%PDF-1.4", maintype="application", subtype="pdf", filename="cv.pdf")
        (eml_dir / f"0{i}_test.eml").write_bytes(bytes(msg))

    sent_log.write_text('[{"to": "a@example.com", "subject": "Application 1"}]', encoding="utf-8")

    queued = list_queued_emails(eml_dir, sent_log)
    assert len(queued) == 2
    assert queued[0].already_sent is True
    assert queued[1].already_sent is False
    assert queued[1].attachments == ["cv.pdf"]

    unsent = select_indices(queued, None)
    assert [item.to_addr for item in unsent] == ["b@example.com"]


def test_resolve_latest_eml_dir_picks_newest_non_empty_batch(tmp_path: Path):
    old_eml = tmp_path / "2026-12-03_batch" / "eml"
    mid_eml = tmp_path / "2026-12-04_batch" / "eml"
    new_empty_eml = tmp_path / "2026-12-07_batch" / "eml"
    for d in (old_eml, mid_eml, new_empty_eml):
        d.mkdir(parents=True)

    (old_eml / "01_old.eml").write_text("To: old@example.com\n\nhi", encoding="utf-8")
    (mid_eml / "01_mid.eml").write_text("To: mid@example.com\n\nhi", encoding="utf-8")

    assert resolve_latest_eml_dir(tmp_path) == mid_eml


def test_preferences_json_merges_roles_and_downranks_less_preferred(tmp_path: Path):
    dummy_pdf = _make_dummy_pdf(tmp_path / "resume.pdf")
    profile = load_candidate_profile(_EXAMPLE_PROFILE, dummy_pdf, _EXAMPLE_PREFS)
    assert profile.preferred_locations == ["Remote", "India"]
    assert "Software Trainer" in profile.target_roles
    assert "AI-Assisted Developer" in profile.target_roles
    assert "Network Engineer Intern" in profile.target_roles
    assert "IT Admin" in profile.target_roles
    assert "Technical Support Engineer" in profile.target_roles
    assert "Software Tester" in profile.less_preferred_roles
    assert "LangGraph" in profile.skills
    assert "Playwright MCP" in profile.skills

    posts = [
        {
            "author": "Campus Academy",
            "text": "Hiring Software Trainer (Fresher) in Chennai! Apply at hr@academy.in",
            "emails": ["hr@academy.in"],
            "applyUrls": [],
        },
        {
            "author": "QA Shop",
            "text": "Hiring Software Tester (Fresher) in Chennai! Apply at qa@shop.in",
            "emails": ["qa@shop.in"],
            "applyUrls": [],
        },
        {
            "author": "NetOps",
            "text": "Hiring Network Engineer Intern (Remote India)! Email net@ops.in",
            "emails": ["net@ops.in"],
            "applyUrls": [],
        },
    ]
    leads = score_posts(posts, profile)
    assert all(not lead.rejected for lead in leads)
    scores = {lead.author: lead.score for lead in leads}
    assert scores["Campus Academy"] > scores["QA Shop"]
    assert scores["NetOps"] > scores["QA Shop"]


def test_compose_validate_and_batch_draft_eml(tmp_path: Path):
    dummy_pdf = _make_dummy_pdf(tmp_path / "candidate_cv.pdf")
    profile = load_candidate_profile(_EXAMPLE_PROFILE, dummy_pdf, _EXAMPLE_PREFS)
    filler_words = " ".join(["engineering"] * 40)
    body = (
        "Dear Hiring Team,\n\n"
        "I am applying for the React Developer position at Example Tech as a 2026 Computer Science "
        "graduate with hands-on experience building responsive React and TypeScript interfaces and "
        "integrating REST APIs cleanly across modern full-stack web applications.\n\n"
        f"In recent full-stack projects using React, Node.js, and PostgreSQL, {filler_words} "
        "helped me ship reliable endpoints and clean UI workflows with GitHub.\n\n"
        "I would welcome the opportunity to contribute practical frontend and backend skills to "
        "your team and have attached my resume for your review and consideration."
    )
    full_email = compose_application_email(body, profile)
    assert f"Portfolio: {profile.portfolio_url}" in full_email
    assert "LinkedIn: https://linkedin.com/in/your-handle" in full_email
    assert validate_application_email(full_email, profile, has_attachment=True) == []

    batch_json = tmp_path / "drafts.json"
    batch_json.write_text(
        json.dumps(
            [{"to": "hr@example.com", "subject": "React Developer Application", "body": body}]
        ),
        encoding="utf-8",
    )
    eml_dir = tmp_path / "eml"
    created = create_email_drafts_from_json(
        batch_json,
        eml_dir=eml_dir,
        profile=profile,
        cleanup_input=True,
    )
    assert len(created) == 1
    assert not batch_json.exists()
    queued = list_queued_emails(eml_dir, tmp_path / "sent.json")
    assert len(queued) == 1
    assert queued[0].attachments == ["candidate_cv.pdf"]
