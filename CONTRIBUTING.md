# Contributing

Thank you for your interest in contributing to **LinkedIn Job Hunt Automation & MCP Server** (`Sjking2025/linkedin-job-hunt-automation`)! Whether you're improving LinkedIn DOM parsers, refining fit-scoring filters, expanding CLI tooling, or updating documentation, this guide outlines how to get started safely.

---

## Table of Contents

- [Getting Started](#getting-started)
- [Project Structure](#project-structure)
- [Architecture & Rules](#architecture--rules)
- [Development Workflow](#development-workflow)
- [Pull Request Checklist](#pull-request-checklist)
- [Privacy & Safety Guidelines](#privacy--safety-guidelines)
- [License](#license)

---

## Getting Started

### Prerequisites

- **Python 3.12+**
- **[uv](https://docs.astral.sh/uv/)** package manager
- **Google Chrome** (or Chromium via Patchright / Playwright)
- A **LinkedIn** account (only needed for live integration tests)

### 1. Clone and install

```powershell
git clone https://github.com/Sjking2025/linkedin-job-hunt-automation.git
cd linkedin-job-hunt-automation
uv sync --group dev
uv run python -m patchright install
```

### 2. Set up local configuration (stays untracked)

```powershell
Copy-Item .env.example .env
Copy-Item job_hunt/candidate_profile.example.md job_hunt/candidate_profile.md
Copy-Item job_hunt/preferences.example.json job_hunt/preferences.json
Copy-Item job_hunt/tracker.example.md job_hunt/tracker.md
```

---

## Project Structure

```text
linkedin-job-hunt-automation/
├── src/
│   ├── linkedin_mcp_server/      # Hexagonal MCP server (domain, ports, application, adapters, container)
│   └── job_hunt_tools/           # Resume PDF parser, fit scorer, digest writer, email queue, Easy Apply stager
├── automation/                   # Portable Antigravity scheduled sidecar template
├── scripts/                      # Sidecar installer & LinkedIn DOM diagnostic script
├── job_hunt/                     # Sanitized *.example.* templates (personal data git-ignored)
├── .agents/                      # Agent skills and human-in-the-loop guardrails
└── tests/                        # Unit tests (must pass without personal PDFs or credentials)
```

---

## Architecture & Rules

### `src/linkedin_mcp_server/` (Hexagonal Architecture)
- **Domain (`domain/`)**: Pure Python models (`@dataclass` with `None` defaults) and defensive HTML parsers — zero imports from `adapters/`.
- **Ports (`ports/`)**: Abstract interfaces (`AuthPort`, `BrowserPort`, `ConfigPort`).
- **Application (`application/`)**: Use cases depending only on ports and domain objects.
- **Adapters (`adapters/`)**: `driven/` (Patchright browser, auth, env config) and `driving/` (CLI, FastMCP tools, error mapping).
- **Container (`container.py`)**: Single composition root wiring concrete adapters.

### `src/job_hunt_tools/` (CLI Pipeline)
- Keep modules focused (`resume_parser.py`, `fit_scorer.py`, `digest_writer.py`, `email_queue.py`, `easy_apply_stager.py`, `cli.py`).
- Preserve human-in-the-loop safety gates: never auto-send emails without explicit user approval or skip `sent_log.json` duplicate checks.

---

## Development Workflow

```powershell
# Run linter and formatter checks
uv run --no-sync ruff check .
uv run --no-sync ruff format --check .

# Run full unit test suite (uses sanitized example templates + tmp_path)
uv run --no-sync pytest -v

# Check CLI help
uv run --no-sync python -m job_hunt_tools --help
```

> **Windows note:** Pass `--no-sync` to `uv run` if Antigravity or another IDE process holds `.venv` binaries open.

---

## Pull Request Checklist

1. Create a feature branch from `main` (`git checkout -b feat/my-change`).
2. Keep line lengths within **100 characters** and add Python 3.12+ type annotations.
3. Add or update unit tests in `tests/` using `job_hunt/*.example.*` fixtures and `tmp_path` (never depend on personal resumes or `.env`).
4. Verify all checks pass before pushing:
   ```powershell
   uv run --no-sync ruff check .
   uv run --no-sync ruff format --check .
   uv run --no-sync pytest -v
   ```
5. Open an issue or pull request at https://github.com/Sjking2025/linkedin-job-hunt-automation/issues.

---

## Privacy & Safety Guidelines

- **Never commit secrets or PII:** Keep `.env`, Gmail App Passwords, personal resumes (`*.pdf`), phone numbers, `.eml` drafts, and `sent_log.json` out of git.
- **Respect human confirmation gates:** Do not bypass login walls, CAPTCHAs, or manual submission/email approval checks.

---

## License

Contributions are licensed under the [MIT License](LICENSE).
