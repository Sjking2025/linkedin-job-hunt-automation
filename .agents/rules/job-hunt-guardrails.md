# Job Hunt & Apply Guardrails

1. **Source of Truth:** Always read `job_hunt/candidate_profile.md` and `job_hunt/tracker.md` before filtering roles, drafting tailored applications, or filling forms. Ask the user for any missing required fields instead of guessing.
2. **Factual Accuracy:** Never fabricate work history, skills, project metrics, certifications, or screening answers.
3. **Human-in-the-Loop Submission:** Never auto-submit a LinkedIn Easy Apply or external ATS application. Always present the completed answers, attached resume file, and target role to the user and wait for explicit confirmation before clicking Submit.
4. **No Auth/CAPTCHA Bypass:** If LinkedIn MCP reports missing authentication, direct the user to run `uv run linkedin-mcp-server --login`. If a browser session hits login, 2FA, or a CAPTCHA/anti-bot gate, pause and let the user complete it directly.
5. **MCP Tool Scope:** Use `linkedin` MCP strictly for discovery/research (it has no apply or messaging tools) and `playwright` MCP or the built-in `browser` subagent for interactive application forms.
6. **Pipeline Hygiene:** Log every shortlisted or applied role in `job_hunt/tracker.md` and store role-specific artifacts under `job_hunt/tailored/<company>-<job_id>/`.
