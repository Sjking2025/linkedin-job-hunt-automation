"""Resume PDF and candidate_profile.md parser."""

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pypdf import PdfReader

_KNOWN_SKILLS = [
    "Java",
    "JavaScript",
    "TypeScript",
    "Python",
    "React",
    "React.js",
    "Next.js",
    "Angular",
    "Node.js",
    "Express",
    "Express.js",
    "Spring Boot",
    "Spring Security",
    "FastAPI",
    "HTML",
    "CSS",
    "Tailwind CSS",
    "MongoDB",
    "PostgreSQL",
    "MySQL",
    "SQL",
    "REST API",
    "RESTful API",
    "MERN",
    "MEAN",
    "CrewAI",
    "Google Gemini",
    "Puppeteer",
    "Firebase",
    "Razorpay",
    "Flyway",
    "Git",
    "GitHub",
    "Postman",
    "Power BI",
    "Docker",
]


@dataclass
class CandidateProfile:
    """Structured candidate profile extracted from resume PDF + candidate_profile.md."""

    name: str
    email: str
    phone: str
    location: str
    linkedin_url: str
    github_url: str
    portfolio_url: str
    resume_path: Path
    resume_text: str
    skills: list[str] = field(default_factory=list)
    target_roles: list[str] = field(default_factory=list)
    less_preferred_roles: list[str] = field(default_factory=list)
    preferred_locations: list[str] = field(default_factory=list)
    preferred_work_type: str = "remote"
    job_types: list[str] = field(default_factory=lambda: ["full_time", "internship"])
    max_experience_years: int = 2
    experience_level: str = "fresher"
    graduation_year: int = 2026
    short_summary: str = ""
    why_this_role: str = ""
    to_confirm_fields: list[str] = field(default_factory=list)


def extract_resume_text(pdf_path: Path) -> str:
    """Extract normalized text from all pages of a PDF resume."""
    if not pdf_path.exists():
        raise FileNotFoundError(f"Resume PDF not found: {pdf_path}")

    reader = PdfReader(str(pdf_path))
    pages_text = [(page.extract_text() or "").strip() for page in reader.pages]
    return "\n\n".join(text for text in pages_text if text)


def load_candidate_profile(
    profile_md_path: Path = Path("job_hunt/candidate_profile.md"),
    resume_pdf_path: Path | None = None,
    preferences_path: Path | None = None,
) -> CandidateProfile:
    """Load and merge candidate_profile.md, preferences.json, and resume PDF text."""
    md_text = profile_md_path.read_text(encoding="utf-8") if profile_md_path.exists() else ""
    prefs_file = preferences_path or (profile_md_path.parent / "preferences.json")
    prefs = _load_preferences(prefs_file)

    resolved_pdf = resume_pdf_path or _extract_resume_path_from_md(
        md_text, profile_md_path.parent.parent
    )
    resume_text = extract_resume_text(resolved_pdf) if resolved_pdf.exists() else ""
    combined = f"{md_text}\n\n{resume_text}"

    skills = _merge_unique(_extract_skills(combined), _extract_technical_skills(prefs))
    to_confirm = _extract_to_confirm_fields(md_text)
    target_roles = _merge_unique(
        _extract_pref_list(prefs, "roles", "primary")
        + _extract_pref_list(prefs, "roles", "secondary")
        + _extract_pref_list(prefs, "roles", "alternative")
        + _extract_pref_list(prefs, "roles", "preferred"),
        _extract_target_roles(md_text),
    )
    less_preferred = _extract_pref_list(prefs, "roles", "less_preferred")
    preferred_locations = _extract_preferred_locations(prefs)

    preferred_work_type, job_types = _extract_work_and_job_types(prefs)

    return CandidateProfile(
        name=_extract_md_field(md_text, "Full Name") or "Sanjay R",
        email=_extract_md_field(md_text, "Email")
        or _first_match(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", resume_text),
        phone=_extract_md_field(md_text, "Phone")
        or _first_match(r"\+91[\s-]?\d{5}[\s-]?\d{5}", resume_text),
        location=_extract_md_field(md_text, "Location (City, Country)")
        or "Chengalpattu, Tamil Nadu, India",
        linkedin_url=_extract_md_field(md_text, "LinkedIn Profile")
        or "https://www.linkedin.com/in/sanjayr005/",
        github_url=_extract_md_field(md_text, "GitHub") or "https://github.com/Sjking2025",
        portfolio_url=_extract_md_field(md_text, "Portfolio / Website")
        or "https://portfolio-mr-sj.vercel.app",
        resume_path=resolved_pdf,
        resume_text=resume_text,
        skills=skills,
        target_roles=target_roles,
        less_preferred_roles=less_preferred,
        preferred_locations=preferred_locations,
        preferred_work_type=preferred_work_type,
        job_types=job_types,
        short_summary=_extract_qa_block(md_text, "Short Professional Summary"),
        why_this_role=_extract_qa_block(md_text, "Why do you want to work here / this role?"),
        to_confirm_fields=to_confirm,
    )


def _extract_resume_path_from_md(md_text: str, repo_root: Path) -> Path:
    raw = _extract_md_field(md_text, "Base Resume Path").strip("` ")
    if raw:
        candidate = Path(raw)
        if not candidate.is_absolute():
            candidate = repo_root / candidate
        if candidate.exists():
            return candidate
    resumes_dir = repo_root / "job_hunt" / "resumes"
    pdfs = sorted(resumes_dir.glob("*.pdf")) if resumes_dir.exists() else []
    if pdfs:
        return pdfs[0]
    return resumes_dir / "resume.pdf"


def _extract_md_field(md_text: str, label: str) -> str:
    pattern = rf"-\s*\*\*{re.escape(label)}:\*\*\s*(.+)"
    m = re.search(pattern, md_text)
    if not m:
        return ""
    val = m.group(1).strip()
    if "To confirm" in val and len(val) < 25:
        return ""
    return val


def _extract_target_roles(md_text: str) -> list[str]:
    primary = _extract_md_field(md_text, "Primary Target Title")
    others = _extract_md_field(md_text, "Other Target Titles")
    raw = ", ".join(filter(None, [primary, others]))
    if not raw:
        return [
            "Full Stack Software Engineer",
            "React Developer",
            "Frontend Developer",
            "MERN Stack Developer",
            "Junior Software Engineer",
        ]
    return [r.strip() for r in raw.split(",") if r.strip()]


def _extract_skills(combined_text: str) -> list[str]:
    found: list[str] = []
    seen: set[str] = set()
    for skill in _KNOWN_SKILLS:
        escaped = re.escape(skill)
        pattern = rf"(?<!\w){escaped}(?!\w)" if re.fullmatch(r"[A-Za-z0-9_ ]+", skill) else escaped
        if re.search(pattern, combined_text, re.IGNORECASE):
            key = skill.lower()
            if key not in seen:
                seen.add(key)
                found.append(skill)
    return found


def _extract_qa_block(md_text: str, heading: str) -> str:
    pattern = rf"-\s*\*\*{re.escape(heading)}:?\*\*:?\s*\n\s*(.+)"
    m = re.search(pattern, md_text)
    return m.group(1).strip() if m else ""


def _extract_to_confirm_fields(md_text: str) -> list[str]:
    fields: list[str] = []
    for line in md_text.splitlines():
        if "**To confirm**" in line or "To confirm" in line:
            m = re.search(r"\*\*([^*]+?):\*\*", line)
            if m:
                fields.append(m.group(1).strip())
    return fields


def _first_match(pattern: str, text: str) -> str:
    m = re.search(pattern, text)
    return m.group(0).strip() if m else ""


def _load_preferences(prefs_path: Path) -> dict[str, Any]:
    if not prefs_path.exists():
        return {}
    try:
        data = json.loads(prefs_path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except json.JSONDecodeError:
        return {}


def _extract_pref_list(prefs: dict[str, Any], section: str, key: str) -> list[str]:
    block = prefs.get(section)
    if not isinstance(block, dict):
        return []
    values = block.get(key)
    if not isinstance(values, list):
        return []
    return [str(v).strip() for v in values if str(v).strip()]


def _merge_unique(primary: list[str], secondary: list[str]) -> list[str]:
    merged: list[str] = []
    seen: set[str] = set()
    for item in [*primary, *secondary]:
        norm = item.lower()
        if norm not in seen:
            seen.add(norm)
            merged.append(item)
    return merged


def _extract_technical_skills(prefs: dict[str, Any]) -> list[str]:
    tech = prefs.get("technical_skills")
    if not isinstance(tech, dict):
        return []
    skills: list[str] = []
    for values in tech.values():
        if isinstance(values, list):
            skills.extend(str(v).strip() for v in values if str(v).strip())
    return skills


def _extract_preferred_locations(prefs: dict[str, Any]) -> list[str]:
    job_prefs = prefs.get("job_preferences")
    if isinstance(job_prefs, dict):
        locs = job_prefs.get("locations")
        if isinstance(locs, dict):
            cities = [str(c).strip() for c in locs.get("preferred_cities", []) if str(c).strip()]
            modes = [
                str(m).strip() for m in locs.get("acceptable_work_modes", []) if str(m).strip()
            ]
            country = str(locs.get("country") or "").strip()
            result = list(cities)
            if any(m.lower() == "remote" for m in modes):
                result.append("Remote")
            if country:
                result.append(country)
            if result:
                return _merge_unique(result, [])

    legacy = _merge_unique(
        _extract_pref_list(prefs, "locations", "preferred"),
        _extract_pref_list(prefs, "locations", "also_acceptable"),
    )
    return legacy or ["Remote", "India"]


def _extract_work_and_job_types(prefs: dict[str, Any]) -> tuple[str, list[str]]:
    job_prefs = prefs.get("job_preferences")
    if isinstance(job_prefs, dict):
        locs = job_prefs.get("locations")
        modes = (
            [str(m).strip() for m in locs.get("acceptable_work_modes", []) if str(m).strip()]
            if isinstance(locs, dict)
            else []
        )
        raw_jt = job_prefs.get("job_types")
        jtypes = (
            [str(j).strip() for j in raw_jt if str(j).strip()]
            if isinstance(raw_jt, list)
            else ["full_time", "internship"]
        )
        return (modes[0] if modes else "remote"), jtypes

    work_types_cfg = prefs.get("work_types") if isinstance(prefs.get("work_types"), dict) else {}
    preferred_work_type = str(work_types_cfg.get("preferred") or "remote")
    raw_job_types = prefs.get("job_types")
    job_types = (
        [str(j) for j in raw_job_types if str(j).strip()]
        if isinstance(raw_job_types, list)
        else ["full_time", "internship"]
    )
    return preferred_work_type, job_types
