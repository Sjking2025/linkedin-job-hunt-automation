# Breaking Programming Stereotypes (BPS) — Sanjay R Content Suite
> Claude Code project context for the BPS LinkedIn series by Sanjay R (@sanjayr005 / MrSj)

## What This Project Is

This workspace contains the full skill suite for creating content in the **Breaking Programming Stereotypes** LinkedIn series. Every skill, reference, and rule is stored in `.agents/skills/`.

When asked to create a BPS post, convert content, or design a thumbnail — follow the skill files exactly.

---

## Skill Suite Overview

| Skill | File | Use when |
|---|---|---|
| **Write new BPS episode** | `.agents/skills/bps_post_writer/SKILL.md` | Starting from a topic/idea |
| **Convert content to BPS** | `.agents/skills/bps_content_converter/SKILL.md` | User provides existing content |
| **Thumbnail rules** | `.agents/skills/bps_thumbnail_rulebook/SKILL.md` | Designing any BPS thumbnail |
| **Thumbnail color theme** | `.agents/skills/bps_thumbnail_themes/SKILL.md` | Picking colors for a thumbnail |
| **General LinkedIn voice** | `.agents/skills/sanjay_linkedin_writer/SKILL.md` | Any LinkedIn post (not BPS) |

**Published episodes reference:**
`.agents/skills/bps_post_writer/resources/published_episodes.md`
→ All 14 episodes Ep01–Ep14 verbatim. Read before any BPS generation.

---

## How to Use the Skills

### Using slash commands (recommended)
```
/bps-write [topic or rough idea]
/bps-convert [paste your content here]
/bps-thumbnail [episode topic]
```

### Manual
1. Tell Claude what you want to create
2. Claude will read the relevant skill file + published_episodes.md first
3. Then generate the output

---

## Series Identity Quick Reference

- **Author:** Sanjay R — @sanjayr005 — MrSj
- **Sign-off:** `— MrSj` (always, every episode)
- **Opening:** Stereotype in quotes → validation → "but incomplete"
- **Body:** Real-world anchor (ATM, login, compiler...) + numbered breakdown `1️⃣ 2️⃣ 3️⃣`
- **Close:** "This was just one [X]. The next episode..." + `— MrSj`
- **Core hashtag:** `#BreakingProgrammingStereotypes` (always first)

## Last Published Episode

Episode 14 (Part 2) — never repeat a stereotype from Ep01–Ep14.
Next episode to write: **Episode 15**.

---

## Rule: Always Read References Before Generating

Any BPS content generation MUST start by reading:
1. The appropriate SKILL.md for the task
2. `published_episodes.md` to calibrate voice and avoid duplication
