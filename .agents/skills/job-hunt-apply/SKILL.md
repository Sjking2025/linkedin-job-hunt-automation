---
name: job-hunt-apply
description: >-
  End-to-end LinkedIn job discovery, company and referral research, tailored
  outreach, and human-gated application execution using the linkedin and
  playwright MCP servers. Use when searching for jobs, evaluating job fit,
  researching hiring managers or companies, preparing tailored application
  materials, or filling LinkedIn Easy Apply and external ATS forms.
---

# Job Hunt & Apply Workflow

Orchestrates **LinkedIn MCP** (read-only discovery and research) together with
**Playwright MCP** / the built-in `browser` subagent (interactive application
forms) and `job_hunt/` workspace files.

## Prerequisites & Verification

1. Read [candidate_profile.md](../../../job_hunt/candidate_profile.md) and
   [tracker.md](../../../job_hunt/tracker.md) before searching or applying.
2. Verify `linkedin` MCP authentication by running a minimal `search_jobs` call
   (`max_pages: 1`). If it returns `"Authentication required"`, stop and instruct
   the user to run `uv run linkedin-mcp-server --login` in an interactive
   terminal, then retry once complete.
3. Confirm the candidate's base resume exists at the path listed in
   `candidate_profile.md` before starting any application flow.

## Workflow Steps

### 1. Discover & Filter Jobs & Hiring Posts (`linkedin` MCP or `playwright` MCP)
- **Feed & Hiring-Post Gems:** Call `search_hiring_posts` (with `keywords`,
  `date_posted`, `sort_by: "date"`, `email_only`, and `skills_filter` from
  `candidate_profile.md`) and `get_feed_posts` to retrieve full post Markdown,
  extracted `mailto:`/inline apply emails, and external links. If the `linkedin`
  MCP session expires or hits headless friction, run the same search directly via
  `playwright` MCP (`browser_navigate` + `browser_evaluate` clicking
  `[data-testid="expandable-text-button"]` and reading `[role="listitem"]`
  cards).
- **Important Query Tip:** Keep LinkedIn content search queries flat (e.g.,
  `hiring React fresher India` or `MERN hiring resume`); avoid deeply nested
  boolean parentheses which LinkedIn search may return 0 results for.
- **Jobs Portal:** Call `search_jobs` with `keywords`, `location`,
  `date_posted`, `job_type`, `experience_level`, `work_type`, `easy_apply`, and
  `sort_by` matching `candidate_profile.md`.
- Call `get_job_details` for promising `job_id`s to inspect full descriptions,
  requirements, work type, and applicant counts.
- Score fit against `candidate_profile.md` (must-have skills, experience level,
  location/remote match, visa/work auth) and append shortlisted roles to
  [tracker.md](../../../job_hunt/tracker.md).

### 2. Research Company & Referrals (`linkedin` MCP)
- Call `get_company_profile` (with `sections: "jobs,posts"`) and
  `get_company_posts` to understand recent priorities, tech stack, and culture.
- Call `search_people` (e.g., `"software engineer recruiter <company>"` or
  `"engineering manager <company>"`) and `get_person_profile` to identify
  potential recruiters or referral contacts.

### 3. Score, Digest & Stage Applications (`job_hunt_tools` CLI)
- **Parse Resume + Profile:** `uv run --no-sync python -m job_hunt_tools profile`
- **Score & Write Daily Digest:** Save raw posts JSON and run
  `uv run --no-sync python -m job_hunt_tools digest --input <posts.json> --cleanup-input`
  (automatically drops `3+`/`5+` yrs, US-only `OPT`/`C2C`, `#OpenToWork`, and
  fee red flags, ranking email-to-apply gems first).
- **Email Queue (Gmail IMAP/SMTP):**
  - `uv run --no-sync python -m job_hunt_tools email --dir <eml_dir> draft --json <drafts.json> --cleanup-json` (validates 100–160 words, 6-field footer, attachment mention, and attaches the resume PDF)
  - `uv run --no-sync python -m job_hunt_tools email list`
  - `uv run --no-sync python -m job_hunt_tools email preview`
  - `uv run --no-sync python -m job_hunt_tools email push-drafts` (uploads `.eml`
    with resume PDF to `[Gmail]/Drafts`)
  - `uv run --no-sync python -m job_hunt_tools email send --indices 1,2`
    (requires explicit approval and prevents duplicate sends via `sent_log.json`)
- **Playwright Easy Apply Staging:**
  `uv run --no-sync python -m job_hunt_tools stage-apply` generates
  pre-fill JSON + human review checklist under `job_hunt/tailored/`.
- When drafting cold application emails, follow [email-writer-prompt.md](./references/email-writer-prompt.md) (`100–160` word body, 3–4 short paragraphs, 1–2 relevant projects, JD-matched skills only) and programmatically inject & validate the permanent 6-field signature via `compose_application_email()` / `validate_application_email()` in `job_hunt_tools.email_queue`.
- When drafting LinkedIn posts or networking notes in Sanjay's voice, follow
  [Sanjay LinkedIn Writer](../../sanjay_linkedin_writer/SKILL.md).
- Keep every claim strictly grounded in `candidate_profile.md` and the actual
  resume; never invent metrics or experience.

### 4. Interactive Apply (`playwright` MCP or `browser` subagent)
- Remember: `linkedin` MCP is **scrape-only** and cannot submit applications.
- Use `playwright` MCP (`browser_navigate`, `browser_snapshot`,
  `browser_fill_form`, `browser_select_option`, `browser_file_upload`,
  `browser_click`) or the `browser` subagent to open
  `https://www.linkedin.com/jobs/view/<job_id>/` or the external ATS URL.
- **Auth / CAPTCHA gate:** If LinkedIn or the ATS prompts for login, 2FA, or a
  CAPTCHA/bot check, pause immediately and ask the user to complete it in the
  browser.
- **Pre-submit gate:** Fill fields and upload the resume, capture a final
  summary of all answers and attachments, and ask the user for explicit
  confirmation before clicking the final **Submit** button.
- Update [tracker.md](../../../job_hunt/tracker.md) with `Status: Applied`,
  `Applied Date`, and notes after submission.

### 5. Cleanup
- Call `linkedin` `close_browser` when finishing a batch of scraping calls to
  release browser resources (credentials remain persisted).

For detailed filter codes, ATS field mapping, and tracker statuses, see
[workflow-reference.md](./references/workflow-reference.md).
