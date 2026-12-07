"""CLI entry point for job_hunt_tools (Parts 2 & 3)."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from job_hunt_tools.digest_writer import build_and_write_digest
from job_hunt_tools.easy_apply_stager import write_apply_staging_files
from job_hunt_tools.email_queue import (
    create_email_draft,
    create_email_drafts_from_json,
    list_queued_emails,
    load_gmail_credentials,
    push_to_gmail_drafts,
    resolve_latest_eml_dir,
    select_indices,
    send_approved_emails,
)
from job_hunt_tools.resume_parser import load_candidate_profile


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="job-hunt",
        description="Resume parsing, fit scoring, daily digests, and Gmail queue CLI",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # profile
    prof = sub.add_parser("profile", help="Parse resume PDF + candidate_profile.md")
    prof.add_argument("--profile-md", default="job_hunt/candidate_profile.md")
    prof.add_argument("--resume", default=None)

    # digest
    dig = sub.add_parser("digest", help="Score raw posts JSON and write daily Markdown digest")
    dig.add_argument(
        "--input", required=True, help="JSON file with list of posts or {posts: [...]}"
    )
    dig.add_argument("--out", default=None, help="Output Markdown path")
    dig.add_argument("--date", default=None, help="Override digest date (YYYY-MM-DD)")
    dig.add_argument("--profile-md", default="job_hunt/candidate_profile.md")
    dig.add_argument(
        "--cleanup-input",
        action="store_true",
        help="Delete the raw --input JSON file after writing the digest",
    )

    # stage-apply
    stage = sub.add_parser("stage-apply", help="Write Playwright Easy Apply pre-fill payload")
    stage.add_argument("--profile-md", default="job_hunt/candidate_profile.md")

    # email
    em = sub.add_parser("email", help="Manage staged .eml drafts and Gmail IMAP/SMTP queue")
    em.add_argument(
        "--dir",
        default=None,
        help="Directory containing .eml files (defaults to latest *_batch/eml)",
    )
    em_sub = em.add_subparsers(dest="email_cmd", required=True)

    em_sub.add_parser("list", help="List queued .eml drafts")

    drf = em_sub.add_parser("draft", help="Create validated .eml drafts with resume PDF attached")
    drf.add_argument("--profile-md", default="job_hunt/candidate_profile.md")
    drf.add_argument("--resume", default=None, help="Override resume PDF path")
    drf.add_argument("--json", dest="json_file", default=None, help="Batch drafts JSON path")
    drf.add_argument("--to", default=None, help="Recipient email for single draft")
    drf.add_argument("--subject", default=None, help="Subject line for single draft")
    drf.add_argument("--body-file", default=None, help="Plain-text body file for single draft")
    drf.add_argument("--filename", default=None, help="Optional .eml filename")
    drf.add_argument(
        "--no-strict",
        action="store_true",
        help="Skip 100-160 word / footer / attachment mention checks",
    )
    drf.add_argument(
        "--cleanup-json",
        action="store_true",
        help="Delete the --json file after creating drafts",
    )

    prev = em_sub.add_parser("preview", help="Preview queued .eml drafts")
    prev.add_argument("--indices", default=None, help="Comma-separated 1-based indices")

    push = em_sub.add_parser("push-drafts", help="Upload queued .eml files to [Gmail]/Drafts")
    push.add_argument("--indices", default=None, help="Comma-separated 1-based indices")

    snd = em_sub.add_parser("send", help="Send approved .eml drafts via Gmail SMTP")
    snd.add_argument("--indices", default=None, help="Comma-separated 1-based indices")
    snd.add_argument(
        "--confirm",
        action="store_true",
        help="Skip interactive prompt after reviewing preview",
    )

    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    if args.command == "profile":
        profile = load_candidate_profile(
            Path(args.profile_md),
            Path(args.resume) if args.resume else None,
        )
        data = asdict(profile)
        data["resume_path"] = str(profile.resume_path)
        data["resume_chars"] = len(profile.resume_text)
        del data["resume_text"]
        print(json.dumps(data, indent=2))
        return

    if args.command == "digest":
        profile = load_candidate_profile(Path(args.profile_md))
        input_path = Path(args.input)
        raw = json.loads(input_path.read_text(encoding="utf-8"))
        posts = raw.get("posts", []) if isinstance(raw, dict) else raw
        out_path, leads = build_and_write_digest(
            posts,
            profile,
            output_path=Path(args.out) if args.out else None,
            run_date=args.date,
        )
        if args.cleanup_input and input_path.exists():
            input_path.unlink()
        matched = sum(1 for lead in leads if not lead.rejected)
        gems = sum(1 for lead in leads if not lead.rejected and lead.emails)
        print(
            f"Wrote {out_path} — scanned={len(leads)}, matched={matched}, "
            f"email_gems={gems}, filtered={len(leads) - matched}"
        )
        return

    if args.command == "stage-apply":
        profile = load_candidate_profile(Path(args.profile_md))
        json_path, md_path = write_apply_staging_files(profile)
        print(f"Staged Playwright pre-fill: {json_path} and {md_path}")
        return

    if args.command == "email":
        if args.email_cmd == "draft":
            from datetime import date

            eml_dir = (
                Path(args.dir)
                if args.dir
                else Path(f"job_hunt/tailored/{date.today().isoformat()}_batch/eml")
            )
            profile = load_candidate_profile(
                Path(args.profile_md),
                Path(args.resume) if args.resume else None,
            )
            strict = not args.no_strict
            if args.json_file:
                created = create_email_drafts_from_json(
                    Path(args.json_file),
                    eml_dir=eml_dir,
                    profile=profile,
                    resume_path=Path(args.resume) if args.resume else None,
                    strict=strict,
                    cleanup_input=args.cleanup_json,
                )
            elif args.to and args.subject and args.body_file:
                body_text = Path(args.body_file).read_text(encoding="utf-8")
                created = [
                    create_email_draft(
                        eml_dir=eml_dir,
                        to_addr=args.to,
                        subject=args.subject,
                        body=body_text,
                        profile=profile,
                        filename=args.filename,
                        resume_path=Path(args.resume) if args.resume else None,
                        strict=strict,
                    )
                ]
            else:
                parser.error("email draft requires --json OR (--to, --subject, and --body-file)")
            for path in created:
                print(f"Created draft: {path}")
            return

        eml_dir = Path(args.dir) if args.dir else resolve_latest_eml_dir()
        queued = list_queued_emails(eml_dir)

        if args.email_cmd == "list":
            if not queued:
                print(f"No .eml files found in {eml_dir}")
                return
            for item in queued:
                status = "SENT" if item.already_sent else "QUEUED"
                atts = ", ".join(item.attachments) or "NONE"
                print(
                    f"[{item.index}] ({status}) To: {item.to_addr} | {item.subject} | Att: {atts}"
                )
            return

        selected = select_indices(queued, args.indices)
        if args.email_cmd == "preview":
            for item in selected:
                print(f"--- [{item.index}] {item.path.name} ---")
                print(f"To: {item.to_addr}")
                print(f"Subject: {item.subject}")
                print(f"Attachments: {', '.join(item.attachments) or 'NONE'}")
                print(f"Preview: {item.body_preview}\n")
            return

        gmail_addr, gmail_pw = load_gmail_credentials()

        if args.email_cmd == "push-drafts":
            pushed = push_to_gmail_drafts(
                selected,
                gmail_address=gmail_addr,
                gmail_app_password=gmail_pw,
            )
            print(f"Uploaded {len(pushed)} draft(s) to [Gmail]/Drafts:")
            for line in pushed:
                print(" -", line)
            return

        if args.email_cmd == "send":
            if not selected:
                print("No unsent matching drafts selected.")
                return
            if not args.confirm:
                print("About to send:")
                for item in selected:
                    print(f"  [{item.index}] To: {item.to_addr} | Subject: {item.subject}")
                answer = input("Type 'SEND' to confirm: ").strip()
                if answer != "SEND":
                    print("Aborted — nothing sent.")
                    return
            sent = send_approved_emails(
                selected,
                gmail_address=gmail_addr,
                gmail_app_password=gmail_pw,
                archive_dir=eml_dir / "sent",
            )
            print(f"Sent {len(sent)} email(s):")
            for line in sent:
                print(" -", line)
