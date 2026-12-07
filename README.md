# LinkedIn Job Hunt Automation & MCP Server

An end-to-end **LinkedIn hiring-post discovery, resume fit scoring, and human-gated application pipeline** built on top of an expanded [LinkedIn MCP Server](https://github.com/eliasbiondo/linkedin-mcp-server) (`FastMCP` + `Patchright`), **Playwright MCP**, a dedicated **`job-hunt-tools`** CLI, and an **Antigravity scheduled automation** that runs daily at 9:00 AM.

Instead of relying solely on the LinkedIn Jobs portal, this system scans **LinkedIn's home feed and hiring posts**, expands truncated `"see more"` text, unwraps `linkedin.com/safety/go` redirect links, extracts direct HR `mailto:` / inline email addresses, filters out senior/spam/visa-restricted noise against your actual PDF resume, outputs clean Markdown digests, and stages validated `.eml` drafts (with your resume PDF attached) and Playwright Easy Apply pre-fills for **explicit human approval**.

---

## Architecture & Workflow

```mermaid
flowchart LR
    A["LinkedIn Feed & Content Searches<br/>(Playwright MCP / linkedin MCP)"] --> B["Expand 'see more' & unwrap links<br/>Extract emails & apply URLs"]
    B --> C["job-hunt-tools digest<br/>(Resume PDF + preferences fit scorer)"]
    C --> D["Daily Markdown Digest<br/>job_hunt/digests/YYYY-MM-DD_hiring_posts.md"]
    C --> E["Clean Email Gems"]
    C --> F["Direct Apply Links"]
    E --> G["job-hunt-tools email draft<br/>Validates 100-160 words + footer + PDF"]
    F --> H["job-hunt-tools stage-apply<br/>Playwright pre-fill JSON + checklist"]
    G --> I{Human Review Gate}
    H --> I
    I -- "email send" --> J["Gmail SMTP (with sent_log.json guard)"]
    I -- "Browser confirm" --> K["Playwright Easy Apply / ATS Pre-fill"]
```

---

## Key Capabilities

### 1. Expanded LinkedIn MCP Server (`src/linkedin_mcp_server`)
| Category | Tools |
| --- | --- |
| **Hiring Posts & Feed (New)** | `search_hiring_posts` · `get_feed_posts` |
| **People** | `get_person_profile` · `search_people` |
| **Companies** | `get_company_profile` · `get_company_posts` |
| **Jobs** | `get_job_details` · `search_jobs` |
| **Browser** | `close_browser` |

- Supports LinkedIn's Ember DOM and modern SDUI (`[role="listitem"]` + `[data-testid="expandable-text-box"]`) views.
- Automatically clicks `[data-testid="expandable-text-button"]`, extracts `mailto:` and inline emails, unwraps `safety/go` redirects, matches against `skills_filter`, ranks email-to-apply gems first, and builds structured Markdown digests.

### 2. Job Hunt Automation CLI (`src/job_hunt_tools`)
Installed both as `python -m job_hunt_tools` and the `job-hunt-tools` entry point:
- **`profile`** — Parses your PDF resume (`pypdf`) + `job_hunt/candidate_profile.md` + optional `job_hunt/preferences.json` into a structured `CandidateProfile`.
- **`digest`** — Deduplicates scanned posts, drops senior (`3+`/`5+` yrs), US-only/visa-restricted, `#OpenToWork` self-promo, unpaid, and fee/comment-bait posts, scores skill/role/location fit (`0–100`), and generates categorized Markdown digests (`--cleanup-input` safely deletes temporary raw JSON).
- **`stage-apply`** — Generates Playwright Easy Apply / external ATS pre-fill JSON + a human review checklist flagging any `"To confirm"` fields.
- **`email draft | list | preview | push-drafts | send`** — Composes and validates `.eml` drafts (`100–160` words, mandatory signature footer, zero placeholders, resume PDF attached), checks `job_hunt/sent_log.json` to block duplicate cold emails, optionally uploads to `[Gmail]/Drafts` via IMAP, and sends explicitly approved indices via Gmail SMTP (`STARTTLS` port `587`).

### 3. Scheduled Daily Automation (`automation/` & `scripts/install_automation.ps1`)
- Ships a portable Antigravity sidecar template (`automation/daily-job-hunt-digest.sidecar.template.json`) pre-configured for **9:00 AM daily** (`CRON_TZ=Asia/Kolkata 0 9 * * *`) with scoped `agent_permissions`.
- Includes workspace skills & rules in `.agents/skills/job-hunt-apply/` and `.agents/rules/job-hunt-guardrails.md`.

---

## Project Structure

```text
linkedin-job-hunt-automation/
├── src/
│   ├── linkedin_mcp_server/      # Hexagonal MCP server + hiring-post/feed tools
│   └── job_hunt_tools/           # Resume parser, fit scorer, digest, email queue, Easy Apply stager
├── automation/
│   └── daily-job-hunt-digest.sidecar.template.json
├── scripts/
│   ├── install_automation.ps1    # Installs sidecar.json to ~/.gemini/config/sidecars/
│   └── diagnose_dom.py           # Live DOM diagnostic helper for LinkedIn views
├── job_hunt/
│   ├── candidate_profile.example.md
│   ├── preferences.example.json
│   ├── tracker.example.md
│   └── resumes/README.md
├── .agents/                      # Agent skills (job-hunt-apply, sanjay_linkedin_writer, BPS) & guardrails
├── tests/                        # Unit tests for post parser, use cases, and job_hunt_tools
├── .env.example
└── pyproject.toml
```

> **Privacy by default:** Personal files (`job_hunt/candidate_profile.md`, `job_hunt/preferences.json`, `job_hunt/tracker.md`, `job_hunt/resumes/*.pdf`, `job_hunt/digests/`, `job_hunt/tailored/`, `job_hunt/sent_log.json`, and `.env`) are git-ignored so resumes, phone numbers, and credentials never leave your machine.

---

## Prerequisites

- **Python 3.12+**
- **[uv](https://docs.astral.sh/uv/)** package manager
- **Google Chrome** (or Chromium via Patchright / Playwright)
- A **LinkedIn** account
- A **Gmail App Password** (for `email send` / `push-drafts`; never use your primary Google password)
- *(Optional)* **Google Antigravity** + `@playwright/mcp@latest` for daily scheduled execution

---

## Quick Start

### 1. Clone and install dependencies
```powershell
git clone https://github.com/Sjking2025/linkedin-job-hunt-automation.git
cd linkedin-job-hunt-automation
uv sync --group dev
uv run python -m patchright install
```

### 2. Configure environment & personal profile
1. Copy `.env.example` to `.env` and fill in `GMAIL_ADDRESS` and `GMAIL_APP_PASSWORD` (plus `LINKEDIN_CHROME_PATH` if needed):
   ```powershell
   Copy-Item .env.example .env
   ```
2. Copy the example templates in `job_hunt/` and place your resume PDF in `job_hunt/resumes/`:
   ```powershell
   Copy-Item job_hunt/candidate_profile.example.md job_hunt/candidate_profile.md
   Copy-Item job_hunt/preferences.example.json job_hunt/preferences.json
   Copy-Item job_hunt/tracker.example.md job_hunt/tracker.md
   ```
3. Update `Base Resume Path` in `job_hunt/candidate_profile.md` to point to your PDF (e.g., `job_hunt/resumes/your_resume.pdf`).

### 3. Authenticate LinkedIn MCP (optional if using Playwright MCP)
```powershell
uv run linkedin-mcp-server --login
```

---

## CLI Usage (`job-hunt-tools`)

> **Windows tip:** If Antigravity holds the `linkedin-mcp-server` virtualenv binary open, pass `--no-sync` to `uv run` to prevent file-lock errors.

```powershell
# 1. Verify resume PDF + profile parsing
uv run --no-sync python -m job_hunt_tools profile

# 2. Score raw posts JSON, write Markdown digest, and clean up temporary input
uv run --no-sync python -m job_hunt_tools digest --input job_hunt/digests/_raw.json --cleanup-input

# 3. Generate Playwright Easy Apply / ATS pre-fill payload & human checklist
uv run --no-sync python -m job_hunt_tools stage-apply

# 4. Build validated .eml drafts with resume PDF attached from batch JSON
uv run --no-sync python -m job_hunt_tools email --dir job_hunt/tailored/2026-12-07_batch/eml draft --json job_hunt/tailored/2026-12-07_batch/drafts.json --cleanup-json

# 5. Inspect queued drafts & preview before sending
uv run --no-sync python -m job_hunt_tools email --dir job_hunt/tailored/2026-12-07_batch/eml list
uv run --no-sync python -m job_hunt_tools email --dir job_hunt/tailored/2026-12-07_batch/eml preview --indices 1,2

# 6. Send ONLY explicitly approved indices via Gmail SMTP (writes to sent_log.json & archives to sent/)
uv run --no-sync python -m job_hunt_tools email --dir job_hunt/tailored/2026-12-07_batch/eml send --indices 1,2
```

---

## Setting Up the Daily 9:00 AM Automation (Antigravity)

1. Run the installer script to generate `~/.gemini/config/sidecars/daily-job-hunt-digest/sidecar.json` pointing to your local clone:
   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts/install_automation.ps1 -Timezone "Asia/Kolkata"
   ```
2. Open Antigravity's **Automations Dashboard** and enable **Daily Job Hunt Digest**.
3. Ensure Antigravity **Keep computer awake** and **Run in background** are enabled in Settings (and your PC isn't sleeping at 9:00 AM).

---

## Guardrails & Safety Rules

- **No auto-send or auto-submit:** Emails are staged as `.eml` drafts and Playwright pre-fills stop before final submission until you confirm.
- **No fabricated claims:** Answers, drafts, and Q&A stay strictly grounded in `candidate_profile.md` and your resume PDF; missing preferences remain marked **To confirm**.
- **Duplicate send protection:** `sent_log.json` prevents sending duplicate cold emails to the same recipient + subject.
- **No auth/CAPTCHA bypass:** If LinkedIn or an ATS prompts for login, 2FA, or bot verification, execution pauses for manual completion.

---

## Development & Verification

```powershell
# Run linter
uv run --no-sync ruff check .

# Run full test suite
uv run --no-sync pytest -v
```

---

## License

This project is licensed under the MIT License. See the [LICENSE](https://github.com/eliasbiondo/linkedin-mcp-server/blob/main/LICENSE) file for details.

---

## Contributing

Contributions are welcome. Please read the [contributing guide](https://github.com/eliasbiondo/linkedin-mcp-server/blob/main/CONTRIBUTING.md) for details on the development workflow and submission process.

---

## Disclaimer

This tool is intended for personal and educational use. Scraping LinkedIn may violate their Terms of Service. Use responsibly and at your own risk. The authors are not responsible for any misuse or consequences arising from the use of this software.
