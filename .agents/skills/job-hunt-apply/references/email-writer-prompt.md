# Job Application Email Writer Spec (Version 2.0)

Concise, personalized, evidence-driven cold application emails designed so an HR professional understands **who Sanjay is, what position he wants, why he is applying, what he has built, what value he brings, and why he should be considered** within **15–30 seconds**.

## Core Formula

`Identity + Intent + Relevance + Evidence + Value + Action`

Flow naturally as **3–4 short paragraphs** (**100–160 words** for the body, excluding the permanent signature). Never answer the questions as explicit labeled headers or dump a resume bullet list.

## Permanent Candidate Identity (Source of Truth)

Never omit, shorten, or fabricate these fields, and never leave placeholders:

- **Name:** Sanjay R
- **Qualification:** B.E. Computer Science and Engineering | 2026 Graduate (`CGPA: 8.2/10`, Fresher / Entry-level)
- **Mobile:** Loaded from `job_hunt/candidate_profile.md`
- **Email:** Loaded from `job_hunt/candidate_profile.md`
- **Portfolio:** https://portfolio-mr-sj.vercel.app
- **GitHub:** https://github.com/Sjking2025
- **LinkedIn:** https://linkedin.com/in/sanjayr005

## Mandatory Structure

1. **Subject:** `Application for [Exact Job Title] – Sanjay R` (or follow employer's required subject format).
2. **Greeting:** `Dear [Company Name] Hiring Team,` (use recruiter's name only when provided).
3. **Introduction (1–2 sentences):** Establish identity (`2026 B.E. Computer Science and Engineering graduate`), exact position, and company.
4. **Relevance (1 sentence):** Connect Sanjay's actual experience/skills directly to the JD's top requirements.
5. **Evidence & Value (1–2 sentences + 1 closing value sentence):** Cite **1–2 relevant projects or internships** with concrete technical work (e.g., `PrintFlow`, `MERN Unique To-Do`, `RKS Info Tech`, `Cognifys`), selecting **only skills matching the JD**, and show the value he brings without hype or unsupported claims.
6. **Call to Action (1–2 sentences):** Invite discussion and mention the attached resume **only when the resume is attached or will be attached**.
7. **Permanent Identity Footer (inject programmatically via `compose_application_email`):**

```text
Best regards,
Sanjay R
B.E. Computer Science and Engineering | 2026 Graduate
Mobile: <from candidate_profile.md>
Email: <from candidate_profile.md>
Portfolio: https://portfolio-mr-sj.vercel.app
GitHub: https://github.com/Sjking2025
LinkedIn: https://linkedin.com/in/sanjayr005
```

## Role-Specific Tailoring

- **React / Frontend Developer:** React.js, JavaScript/TypeScript, UI implementation, API integration, relevant React work.
- **MERN / Full Stack Developer:** React.js, Node.js, Express.js, MongoDB, REST APIs, full-stack projects / RKS Info Tech internship.
- **Java / Spring Boot Developer:** Core Java, Spring Boot, Spring Security, PostgreSQL, REST APIs, `PrintFlow` (stateless auth, Flyway migrations, webhook verification).
- **AI Engineer / AI-Assisted Developer:** AI-assisted workflows, agent frameworks (`Google ADK`, `LangGraph`, `CrewAI`), practical projects—never present tool familiarity as senior AI engineering experience.
- **Software / Technical Trainer:** Programming fundamentals, full-stack projects, technical communication, mentoring/training interest.
- **Network Engineer / IT Support / IT Admin:** Relevant networking, cloud, Linux, troubleshooting, infrastructure, and cybersecurity knowledge.
- **Always:** Only cite verified details from `job_hunt/candidate_profile.md`, `job_hunt/preferences.json`, and `Sanjay_R_Resume_Oct3_2k26.pdf`. Never write `"Why should you hire me?"`, `"I am the best candidate"`, or bulleted skill dumps.
