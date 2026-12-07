"""Gmail IMAP/SMTP email-queue manager with PDF attachment check and batch approval."""

import email
import imaplib
import json
import os
import re
import shutil
import smtplib
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from email import policy
from email.message import EmailMessage
from pathlib import Path

from dotenv import load_dotenv

from job_hunt_tools.resume_parser import CandidateProfile

_IMAP_HOST = "imap.gmail.com"
_IMAP_PORT = 993
_SMTP_HOST = "smtp.gmail.com"
_SMTP_PORT = 587
_PLACEHOLDER_RE = re.compile(
    r"\[(?:Your\s+(?:Name|Email|Phone|Portfolio|GitHub|LinkedIn)|Company\s+Name|INSERT[^\]]*)\]",
    re.IGNORECASE,
)


@dataclass
class QueuedEmail:
    """Metadata for a staged .eml application draft."""

    index: int
    path: Path
    to_addr: str
    subject: str
    attachments: list[str]
    body_preview: str
    already_sent: bool = False


def load_gmail_credentials() -> tuple[str, str]:
    """Load GMAIL_ADDRESS and GMAIL_APP_PASSWORD from .env or environment."""
    load_dotenv()
    for env_file in (".env.local", ".env"):
        if Path(env_file).exists():
            load_dotenv(env_file, override=True)

    address = os.environ.get("GMAIL_ADDRESS", "").strip()
    app_password = os.environ.get("GMAIL_APP_PASSWORD", "").strip()
    if not address or not app_password:
        raise RuntimeError(
            "Missing GMAIL_ADDRESS or GMAIL_APP_PASSWORD in environment / .env. "
            "Set a Gmail App Password before pushing drafts or sending."
        )
    return address, app_password


def load_sent_log(log_path: Path = Path("job_hunt/sent_log.json")) -> list[dict[str, str]]:
    """Load previously sent email records to prevent duplicate cold emails."""
    if not log_path.exists():
        return []
    try:
        data = json.loads(log_path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except json.JSONDecodeError:
        return []


def append_sent_log(
    entry: dict[str, str],
    log_path: Path = Path("job_hunt/sent_log.json"),
) -> None:
    """Append a sent email record to sent_log.json."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    records = load_sent_log(log_path)
    records.append(entry)
    log_path.write_text(json.dumps(records, indent=2), encoding="utf-8")


def resolve_latest_eml_dir(tailored_root: Path = Path("job_hunt/tailored")) -> Path:
    """Return the newest *_batch/eml directory containing queued .eml drafts."""
    if not tailored_root.exists():
        return tailored_root

    candidates = [
        batch_dir / "eml"
        for batch_dir in tailored_root.iterdir()
        if batch_dir.is_dir() and batch_dir.name.endswith("_batch") and (batch_dir / "eml").is_dir()
    ]
    if not candidates:
        return tailored_root

    non_empty = [d for d in candidates if any(d.glob("*.eml"))]
    pool = non_empty or candidates
    pool.sort(key=lambda d: (d.parent.name, d.stat().st_mtime), reverse=True)
    return pool[0]


def list_queued_emails(
    eml_dir: Path,
    sent_log_path: Path = Path("job_hunt/sent_log.json"),
) -> list[QueuedEmail]:
    """Read all .eml files in eml_dir and check against sent_log.json."""
    if not eml_dir.exists():
        return []

    sent_records = load_sent_log(sent_log_path)
    sent_keys = {
        (r.get("to", "").lower(), r.get("subject", "").strip().lower()) for r in sent_records
    }

    queued: list[QueuedEmail] = []
    for idx, eml_path in enumerate(sorted(eml_dir.glob("*.eml")), 1):
        msg = email.message_from_bytes(eml_path.read_bytes(), policy=policy.default)
        to_addr = str(msg.get("To", "")).strip()
        subject = str(msg.get("Subject", "")).strip()
        attachments = [part.get_filename() or "attachment" for part in msg.iter_attachments()]
        body_part = msg.get_body(preferencelist=("plain",))
        body_text = body_part.get_content() if body_part else ""
        preview = " ".join(str(body_text).split())[:180]
        already_sent = (to_addr.lower(), subject.lower()) in sent_keys

        queued.append(
            QueuedEmail(
                index=idx,
                path=eml_path,
                to_addr=to_addr,
                subject=subject,
                attachments=attachments,
                body_preview=preview,
                already_sent=already_sent,
            )
        )
    return queued


def select_indices(queued: list[QueuedEmail], indices: str | None) -> list[QueuedEmail]:
    """Filter queued emails by comma-separated 1-based indices (or all unsent)."""
    if not indices:
        return [item for item in queued if not item.already_sent]

    chosen: set[int] = set()
    for token in indices.split(","):
        token = token.strip()
        if token.isdigit():
            chosen.add(int(token))
    return [item for item in queued if item.index in chosen and not item.already_sent]


def push_to_gmail_drafts(
    items: list[QueuedEmail],
    *,
    gmail_address: str,
    gmail_app_password: str,
) -> list[str]:
    """Upload staged .eml drafts to Gmail's [Gmail]/Drafts folder via IMAP."""
    if not items:
        return []

    pushed: list[str] = []
    with imaplib.IMAP4_SSL(_IMAP_HOST, _IMAP_PORT, timeout=15) as imap:
        imap.login(gmail_address, gmail_app_password)
        for item in items:
            raw_bytes = _rewrite_sender(item.path.read_bytes(), gmail_address)
            status, _ = imap.append(
                '"[Gmail]/Drafts"',
                r"(\Draft)",
                imaplib.Time2Internaldate(time.time()),
                raw_bytes,
            )
            if status != "OK":
                raise RuntimeError(f"IMAP APPEND failed for {item.path.name}: {status}")
            pushed.append(f"{item.to_addr} ({item.subject})")
    return pushed


def send_approved_emails(
    items: list[QueuedEmail],
    *,
    gmail_address: str,
    gmail_app_password: str,
    sent_log_path: Path = Path("job_hunt/sent_log.json"),
    archive_dir: Path | None = None,
) -> list[str]:
    """Send explicitly approved .eml files via Gmail SMTP and log each send."""
    if not items:
        return []

    sent_items: list[str] = []
    with smtplib.SMTP(_SMTP_HOST, _SMTP_PORT, timeout=30) as smtp:
        smtp.ehlo()
        smtp.starttls()
        smtp.ehlo()
        smtp.login(gmail_address, gmail_app_password)

        for item in items:
            msg = email.message_from_bytes(item.path.read_bytes(), policy=policy.default)
            if "From" in msg:
                msg.replace_header("From", gmail_address)
            else:
                msg["From"] = gmail_address
            if "X-Unsent" in msg:
                del msg["X-Unsent"]

            smtp.send_message(msg)

            append_sent_log(
                {
                    "timestamp": datetime.now(UTC).isoformat(),
                    "to": item.to_addr,
                    "subject": item.subject,
                    "file": item.path.name,
                },
                log_path=sent_log_path,
            )
            sent_items.append(f"{item.to_addr} ({item.subject})")

            if archive_dir is not None:
                archive_dir.mkdir(parents=True, exist_ok=True)
                shutil.move(str(item.path), str(archive_dir / item.path.name))

    return sent_items


def _rewrite_sender(raw_bytes: bytes, gmail_address: str) -> bytes:
    """Ensure the From header matches the authenticated Gmail address."""
    msg = email.message_from_bytes(raw_bytes, policy=policy.default)
    if isinstance(msg, EmailMessage):
        if "From" in msg:
            msg.replace_header("From", gmail_address)
        else:
            msg["From"] = gmail_address
    return bytes(msg)


def build_permanent_signature(profile: CandidateProfile) -> str:
    """Build the mandatory 6-field permanent candidate signature footer."""
    linkedin = profile.linkedin_url.replace("https://www.", "https://").rstrip("/")
    return "\n".join(
        [
            "Best regards,",
            profile.name,
            f"B.E. Computer Science and Engineering | {profile.graduation_year} Graduate",
            f"Mobile: {profile.phone}",
            f"Email: {profile.email}",
            f"Portfolio: {profile.portfolio_url}",
            f"GitHub: {profile.github_url}",
            f"LinkedIn: {linkedin}",
        ]
    )


def compose_application_email(body: str, profile: CandidateProfile) -> str:
    """Strip trailing sign-off if present and append the permanent signature footer."""
    cleaned = re.sub(
        r"\n+(?:best\s+regards|regards|sincerely),?\s*\n.*$",
        "",
        body.strip(),
        flags=re.IGNORECASE | re.DOTALL,
    ).strip()
    return f"{cleaned}\n\n{build_permanent_signature(profile)}"


def validate_application_email(
    email_text: str,
    profile: CandidateProfile,
    *,
    has_attachment: bool = True,
) -> list[str]:
    """Validate body length (100-160 words), paragraph count, placeholders, and footer."""
    issues: list[str] = []
    if _PLACEHOLDER_RE.search(email_text):
        issues.append("Contains unreplaced placeholder token")

    body_part = re.split(r"\n\s*Best regards,", email_text, maxsplit=1, flags=re.IGNORECASE)[
        0
    ].strip()
    words = len(body_part.split())
    if words < 100 or words > 160:
        issues.append(f"Body word count {words} outside target range 100-160")

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", body_part) if p.strip()]
    if len(paragraphs) < 3 or len(paragraphs) > 4:
        issues.append(f"Body paragraph count {len(paragraphs)} outside target range 3-4")

    linkedin = profile.linkedin_url.replace("https://www.", "https://").rstrip("/")
    required_fields = {
        "name": profile.name,
        "mobile": profile.phone,
        "email": profile.email,
        "portfolio": profile.portfolio_url,
        "github": profile.github_url,
        "linkedin": linkedin,
    }
    for label, expected in required_fields.items():
        if expected and expected not in email_text:
            issues.append(f"Missing permanent footer field: {label}")

    mentions_attach = bool(re.search(r"\battach(?:ed|ment)\b", body_part, re.IGNORECASE))
    if has_attachment and not mentions_attach:
        issues.append("Resume is attached but email body does not mention attachment")
    if not has_attachment and mentions_attach:
        issues.append("Email body mentions attachment when no resume is attached")

    return issues


def create_email_draft(
    *,
    eml_dir: Path,
    to_addr: str,
    subject: str,
    body: str,
    profile: CandidateProfile,
    filename: str | None = None,
    resume_path: Path | None = None,
    strict: bool = True,
) -> Path:
    """Create a validated .eml draft with the candidate's resume PDF attached."""
    eml_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = resume_path or profile.resume_path
    has_pdf = pdf_path.exists()
    if strict and not has_pdf:
        raise FileNotFoundError(f"Resume PDF not found: {pdf_path}")

    full_body = compose_application_email(body, profile)
    if strict:
        issues = validate_application_email(full_body, profile, has_attachment=has_pdf)
        if issues:
            raise ValueError("; ".join(issues))

    msg = EmailMessage()
    msg["From"] = profile.email
    msg["To"] = to_addr.strip()
    msg["Subject"] = subject.strip()
    msg["X-Unsent"] = "1"
    msg.set_content(full_body)
    if has_pdf:
        msg.add_attachment(
            pdf_path.read_bytes(),
            maintype="application",
            subtype="pdf",
            filename=pdf_path.name,
        )

    out_name = _resolve_draft_filename(eml_dir, subject, filename)
    out_path = eml_dir / out_name
    out_path.write_bytes(bytes(msg))
    return out_path


def create_email_drafts_from_json(
    json_path: Path,
    *,
    eml_dir: Path,
    profile: CandidateProfile,
    resume_path: Path | None = None,
    strict: bool = True,
    cleanup_input: bool = False,
) -> list[Path]:
    """Create one or more validated .eml drafts from a JSON file of {to, subject, body}."""
    raw = json.loads(json_path.read_text(encoding="utf-8"))
    items = raw.get("drafts", []) if isinstance(raw, dict) else raw
    created: list[Path] = []
    for entry in items:
        created.append(
            create_email_draft(
                eml_dir=eml_dir,
                to_addr=str(entry["to"]),
                subject=str(entry["subject"]),
                body=str(entry["body"]),
                profile=profile,
                filename=entry.get("filename"),
                resume_path=resume_path,
                strict=strict,
            )
        )
    if cleanup_input and json_path.exists():
        json_path.unlink()
    return created


def _resolve_draft_filename(eml_dir: Path, subject: str, filename: str | None) -> str:
    if filename:
        safe = Path(filename).name
        return safe if safe.endswith(".eml") else f"{safe}.eml"
    existing = sorted(eml_dir.glob("*.eml"))
    next_idx = len(existing) + 1
    slug = re.sub(r"[^a-z0-9]+", "_", subject.lower()).strip("_")[:48] or "draft"
    return f"{next_idx:02d}_{slug}.eml"
