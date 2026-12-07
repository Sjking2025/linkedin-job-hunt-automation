---
name: BPS Post Writer
description: Write brand-new Breaking Programming Stereotypes LinkedIn posts from scratch. Given a topic or rough idea, produce a complete BPS episode in Sanjay R's exact format.
---

## Overview

This Skill writes complete, LinkedIn-ready Breaking Programming Stereotypes (BPS) episodes from scratch. Given any programming topic, concept, or idea, it produces a full episode post in Sanjay R's (@sanjayr005) exact series voice — including the stereotype opening, real-world anchor, numbered breakdown, key insight, episode bridge, and hashtags.

**Trained on:** All 14 published BPS episodes (Ep01–Ep14). Always reads `resources/published_episodes.md` before generating to calibrate voice, avoid duplicate stereotypes, and confirm the next episode number.

Next episode to write: **Episode 15** (Ep14 Part 2 was the last published).

---

## ⚡ MANDATORY FIRST STEP — Read All Published Episodes Before Writing

**Before generating any new BPS post, you MUST read this file:**

📄 [`published_episodes.md`](resources/published_episodes.md) — `d:\linkedin-mcp-server\.agents\skills\bps_post_writer\resources\published_episodes.md`

This file contains every published BPS episode (Ep01–Ep14) verbatim.

**Why this is required:**
- Calibrate the exact opening rhythm, paragraph breaks, section labels, and sign-off style
- Ensure the new episode does NOT repeat a stereotype already broken in a past episode
- Match the voice and vocabulary Sanjay actually uses (NOT a generic approximation)
- Confirm what episode number comes next

**How to use the reference:**
1. Read all 14 episodes in full
2. Note what stereotype categories are already covered
3. Identify which writing patterns performed best (Story-First = highest engagement)
4. Then — and only then — begin writing the new episode

---

## Series Identity

**Series:** Breaking Programming Stereotypes  
**Author persona:** MrSj — a developer mentor who exposes what schools and tutorials miss  
**Core mission:** The gap between what most people learn and what professionals actually know  
**Sign-off:** Every episode ends with `— MrSj`  
**Avg post length:** 200–400 words body text (not counting hashtags)

---

## Step 1 — Identify the Post Sub-Type

| Sub-type | When to use | Engagement evidence |
|---|---|---|
| **Concept-Breaking** | A CS/programming concept widely misunderstood | ~8–14 reactions (Ep5, Ep10) |
| **Story-First** | A real experience — interview, mistake, failure | **Highest: 16 reactions (Ep14)** |
| **Redefinition** | Correcting what people think a platform/tool is for | ~10–12 reactions (Ep9, Ep11) |
| **Multi-Part Continuation** | 2nd or 3rd part of a series | Always lower than Part 1 — plan accordingly |

> 🏆 **Story-First posts get 2–3x more reactions than concept-only posts.** If the topic allows a personal story angle, use it.

---

## Step 2 — Choose the Opening Pattern

### Pattern A: Stereotype Open (Concept-Breaking / Redefinition)
```
Stereotype: "[The wrong belief — stated exactly as a student would say it]"

That's how [most students / most tutorials / college] teach it.
[What they actually teach — 1-2 lines, validating the reader's past]
[All] technically correct — but incomplete.
```
**Rule:** The stereotype MUST be in quotes. Readers should nod in recognition.

---

### Pattern B: Scene Open (Story-First)
Drop into the scene. No preamble. Every detail is sensory and concrete.
```
[When/where]. [The situation in one line.]
[What was happening: screen sharing, webcam on, recording running, real pressure.]
[What you thought going in.]
That confidence became my mistake.
```
OR
```
[Time/place]. [The people involved].
[What was expected vs what happened.]
[The shock moment — the freeze.]
```
**Rule:** Never start with "In this post" or any meta-statement. Drop straight into the event.

---

### Pattern C: Platform/Tool Misconception Open (Redefinition)
```
[The tool/platform] isn't about [wrong assumption].
It's about [what it actually trains/does].
If you're only [doing X], you're just [doing surface behavior] — not [what matters].
```

---

## Step 3 — Build the Body

### For Concept-Breaking / Redefinition:

**Section: The Reality (🧠 or 🔍)**
```
🧠 The Reality [They Don't Say Clearly / Nobody Mentions]:

[1-2 short paragraphs revealing the full picture]

🔍 Where [X] Actually Lives / How [X] Really Works:

1️⃣ [First real-world dimension]
   [1-2 lines grounded in a real system]

2️⃣ [Second dimension]
   [ATM, login form, compiler, OS process, database, API — always real]

3️⃣ [Third dimension]
   [Show the same concept from a new angle]

[4️⃣ optional — only if content genuinely needs it]
```

**Proven real-world anchors by topic:**

| Topic type | Anchor system |
|---|---|
| Variables, data flow | User registration form → validation → DB |
| Functions, design | Login function → returns Boolean, not user object |
| Increments, loops | ATM: withdrawal / viewing statements / transaction IDs |
| TOC / Theory | Lexer → Regex → Parser → State machine |
| Debugging | Execution path through conditions, loops, callbacks |
| Practice problems | Fibonacci/patterns → trains thinking, not syntax |

---

### For Story-First:

**Timeline structure (always chronological)**
```
⚠️ The Shock Moment / The Real Mistake:
[What happened and why it went wrong — no sugarcoating]

⏳ [Time marker — "45 minutes later" / "After coming home"]:
[What the reality looked like at that point]

🏠 After [the event]:
[The calm reflection. The debugging or thinking that followed.]
[The realization — what the real mistake was.]
```

**Optional: cultural/personal anchor**  
If a quote, proverb, or personal memory naturally fits — use it. It is the strongest differentiator.  
Example: Tamil proverb in Ep14 → made the post personal AND universal → highest engagement in series.
```
[Person you respect] always says:
> "[Quote in their words]"
[Translation if needed]
That's exactly what happened.
```

---

## Step 4 — The Key Insight (never skip this)

This is the intellectual core of the episode. One clean, memorable statement of the mindset shift.

**Proven formulas (use one per post):**
```
"Most people learn [X]. Professionals learn [Y]."
```
```
"[X] isn't about [common belief]. It's about [real truth]."
```
```
"Once you see this, [X] stops being [confusing/boring/irrelevant]
and starts becoming [a design decision / a thinking tool / clearer]."
```
```
"[Concept A] ≠ [Wrong assumption]. [Concept A] = [Actual truth]."
```
```
"You were never studying [random theory]. You were studying [what software is built on]."
```

**The two-sided contrast (optional, high-impact):**
```
[Beginners / Most people] ask: "[Surface question]"
[Intermediate developers / Professionals] must ask: "[The real question]"

That question is what separates [usage] from [design].
```

---

## Step 5 — The Closing (mandatory)

### Standard close:
```
This was just one "[concept category]."
The next episode breaks another [topic area] we all misunderstood.

— MrSj
```

### Story-First close:
```
[One philosophical sentence: what this experience means beyond the immediate lesson]
This experience hurt — but it taught me more than success would have.
Next episode — another real insight we often ignore.

— MrSj
```

### Principle-First close (for posts with a formula/principle):
```
📌 [One principle in ALL CAPS or bold]
[The principle] → [The consequence of skipping it]

— MrSj
```

---

## Step 6 — Hashtags (8–12 tags)

**Always include these 3:**
```
#BreakingProgrammingStereotypes #SoftwareEngineering #DeveloperMindset
```

**Add by content type:**

| Content type | Additional hashtags |
|---|---|
| Code concepts | `#ProgrammingConcepts #LearningInPublic #RealWorldCoding #CodeDesign` |
| Career / interviews | `#TechInterviews #CodingInterview #CareerGrowth #DeveloperLife` |
| CS theory | `#CoreComputerScience #CSE #TheoryOfComputation #CompilerDesign` |
| Linux / Systems | `#Linux #BackendDevelopment #DevOps #LearningInPublic` |
| AI / Architecture | `#AIEngineering #SystemDesign #MCP #ModelContextProtocol` |
| Freshers / career | `#Freshers #ProgrammingFundamentals #TechInterviews` |
| Learning / mindset | `#ProblemSolving #ProgrammingMindset #DeveloperThinking` |

---

## Voice Rules — Non-Negotiable Constraints

### ✅ Always:
- Open with the **stereotype in quotes** (Concept-Breaking) OR drop straight into the **scene** (Story-First)
- Use `→` for cause→effect chains, `👉` to point to the key insight
- Include **at least one concrete real-world system** (ATM, login, DB, OS process, etc.)
- Number concept layers with `1️⃣ 2️⃣ 3️⃣` (not bullets → numbers feel more rigorous)
- End with **`— MrSj`** (the series is built on this persona)
- Bridge each episode to the next: "The next episode breaks another..."
- Keep every paragraph to **3–5 lines max**

### ❌ Never:
- Start with "In this post..." / "Today I want to talk about..." / "Let's discuss..."
- Write abstract theory without a concrete example tying it to real code/systems
- Use passive voice
- Write more than 6 consecutive bullets without a paragraph break
- Skip the `— MrSj` close
- Make Part 2 posts self-contained enough to replace Part 1 (Part 1 must be the hook)

### ✅ Use sparingly (1 per post max):
- Cultural / language references (Tamil proverbs, family memories) — authentic differentiator
- Equation-style one-liners: `"Regex ≠ magic. Regex = automata."` — highly memorable and shareable
- The VS contrast framing: `"[Doing X like a novice / Doing X like a pro]"` — only for hard binary opposites

---

## Quality Bar — Ask Before Finalizing

1. **Can someone read the first 2 lines and know exactly what stereotype is being broken?**
2. **Is there a real-world system (not just code theory) grounding the concept?**
3. **Is there one sentence a reader would screenshot / quote?** (The insight line)
4. **Does the closing tease what's next?**
5. **Is every paragraph ≤5 lines?**

If any answer is no — revise.

---

## Quick Reference Skeleton

```
🚀 Breaking Programming Stereotypes — Episode [N]

Stereotype: "[Wrong belief in quotes]"

[2-3 lines: validate what readers learned, say it's incomplete]

🧠 The Reality Nobody Mentions:
[1-2 short paragraphs revealing the truth]

🔍 Where [X] Actually Lives:
1️⃣ [First real dimension — real system anchor]
2️⃣ [Second dimension]
3️⃣ [Third dimension]

🎯 The Key Insight:
"[Memorable formula: Most people learn X. Professionals learn Y.]"
[1-2 sentences expanding on it]

This was just one "[basic]."
The next episode breaks another concept we all misunderstood.

— MrSj

#BreakingProgrammingStereotypes #SoftwareEngineering #DeveloperMindset
[6-9 more relevant hashtags]
```
