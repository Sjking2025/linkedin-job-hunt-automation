---
name: BPS Content Converter
description: Convert any content—articles, notes, ideas, or experiences—into a Breaking Programming Stereotypes LinkedIn episode in Sanjay R's exact series style and voice.
---

## Overview

This Skill converts ANY provided content into a complete, LinkedIn-ready Breaking Programming Stereotypes (BPS) episode post. Input can be anything: a tutorial, raw notes, a personal experience, an article, a video script, or a rough idea. The Skill extracts the hidden stereotype, finds the real-world truth, and rebuilds it in Sanjay R's (@sanjayr005) exact BPS format and voice.

**Trained on:** All 14 published BPS episodes (Ep01–Ep14). Always reads `resources/published_episodes.md` to calibrate voice and avoid duplicating a stereotype already covered.

Next episode number: **Episode 15** (Ep14 Part 2 was the last published).

---

## ⚡ MANDATORY FIRST STEP — Read All Published Episodes Before Converting

**Before converting any content into a BPS post, you MUST read this file:**

📄 [`published_episodes.md`](../bps_post_writer/resources/published_episodes.md) — `d:\linkedin-mcp-server\.agents\skills\bps_post_writer\resources\published_episodes.md`

This file contains every published BPS episode (Ep01–Ep14) verbatim.

**Why this is required:**
- Absorb the exact rhythm of how Sanjay opens, breaks sections, and closes posts
- Ensure the converted post does NOT duplicate a stereotype already broken in a published episode
- Calibrate vocabulary, emoji usage, paragraph density, and sign-off format from real examples
- Use the published episodes as the style benchmark — NOT your own interpretation of the style guide
- Determine the correct next episode number for the title line

**How to use the reference:**
1. Read all 14 published episodes end-to-end
2. Identify the closest matching published episode to the input content
3. Use that episode as your structural model for the conversion
4. Then convert the input content into a new episode in that same structure and voice

---

## What This Skill Does

Take ANY input and produce a LinkedIn-ready BPS episode post by:
1. Mining the content for its hidden stereotype
2. Extracting the real-world truth it reveals
3. Rebuilding it in Sanjay's proven BPS structure and voice
4. Attaching the correct series identity, sign-off, and hashtags

---

## Step 1 — Analyze the Input (Always Do This First)

Extract these 5 things from whatever content the user provides:

| Extract | Question to ask |
|---|---|
| **The Stereotype** | What wrong belief does this content challenge (or do most people hold about this topic)? |
| **The Reality** | What does this content actually reveal that people miss? |
| **Real-world anchor** | What concrete system connects to this? (ATM, login form, compiler, OS process, DB…) |
| **The Core Insight** | One sentence: the mindset shift this content creates |
| **Content Category** | Concept-based / Story-based / Tool-redefinition / Academic-to-real |

**If the content is a personal story or experience:** → use Story-First sub-type  
**If the content is a concept explanation or tutorial:** → use Concept-Breaking sub-type  
**If the content reframes what a platform/tool is for:** → use Redefinition sub-type

---

## Step 2 — Conversion Map

```
INPUT: [Content in any format]
         ↓
IDENTIFY: Content category (concept / story / tool / academic)
         ↓
STEREOTYPE: "Quote the wrong belief most people hold about this topic"
         ↓
REALITY: The actual truth the content reveals
         ↓
REAL-WORLD ANCHOR: Pick or create a concrete system that makes this tangible
         ↓
NUMBERED LAYERS: Break the reality into 2–4 distinct real-world dimensions
         ↓
KEY INSIGHT: One quotable sentence (formula below)
         ↓
CLOSE + SIGN-OFF: "This was just one..." + — MrSj
         ↓
HASHTAGS: 8–12 relevant tags
```

---

## Step 3 — Conversion Rules by Input Type

### A. Converting Concept Explanations / Tutorials
*Input: a how-to, definition, documentation, article*

1. **Find what people commonly get wrong** → that IS the stereotype (put it in quotes)
2. **Take the correct understanding** and frame it as "what professionals actually see"
3. **Find or create a real-world anchor** — pick from this proven table:

| Topic | Real-world anchor |
|---|---|
| Variables, data types | Registration form → validation → DB pipeline |
| Functions / methods | Login function: inputs = String, return = Boolean |
| Loops / increment | ATM: withdrawal (pre-decrement), statements (post-increment), TxID (pre-increment) |
| Debugging | Execution path — conditions, loops, callbacks — not line-by-line reading |
| TOC / Formal languages | Lexer (Finite Automata), Parser (PDA), Regex (token rules), States (program flow) |
| APIs / Servers | Request→Response vs AI context-aware MCP architecture |
| DSA / Algorithms | Algorithms as thinking tools, not memorized solutions |
| OOP / Design patterns | Code that "works" vs code that is designed to handle change |
| Linux | Not commands — seeing how processes, memory, and files actually behave |

4. **Apply the numbered breakdown** `1️⃣ 2️⃣ 3️⃣` — never more than 4

---

### B. Converting Personal Experiences / Stories
*Input: something that happened — interview, mistake, project, failure*

Use **Story-First** sub-type. Open at the scene — no intro.

**5-step story structure:**
```
1. SCENE: Set the situation. Concrete. Sensory.
   (When/where/who/what was at stake)

2. CONFIDENCE TRAP: What you thought going in. The mistake.
   "I thought: 'This is easy.' That confidence became my mistake."

3. THE REALITY: What actually happened.
   (Honest. No sugarcoating.)

4. THE CLARITY MOMENT: Calm reflection after the event.
   "I opened the code again. Then I realized: I skipped the most important step — thinking."

5. THE PRINCIPLE: Extract to a formula.
   "THINK → PLAN → THEN CODE"
```

**Optional but powerful:** Add a cultural anchor — a proverb, a quote from a parent, a childhood memory that maps to the lesson. Ep14 used a Tamil proverb and got the highest engagement in the entire series (16 reactions). Authenticity > polish.

---

### C. Converting Articles / External Content
*Input: someone else's article, a LinkedIn post, a YouTube video script*

1. Strip all fluff — find the core contrarian claim
2. Re-anchor to a programmer's lived experience
3. Add the "schools don't tell you" framing where applicable
4. Rebuild in BPS structure — do not quote the source verbatim

---

### D. Converting Raw Notes / Rough Ideas
*Input: bullet points, brain dump, rough notes*

1. Identify the seed insight in the notes
2. Ask: "What would most developers assume about this topic before reading?" → that's the stereotype
3. Ask: "What does this content correct or deepen?" → that's the reality
4. Build out the real-world anchor (invent one if needed — it must be concrete)
5. Write the post

---

## Step 4 — Write the Post

### Title Line (mandatory)
```
🚀 Breaking Programming Stereotypes — Episode [N]
[Optional topic subtitle]
```
Multi-part: `Episode [N] (Part [X])` | `Episode [N] (Part [X] of [Y])`

---

### Opening (choose one — see conversion rules above)

**Concept-Breaking / Redefinition opening:**
```
Stereotype: "[Wrong belief — exactly as a student would say it]"

That's how [most students / college / most tutorials] teach it.
[1-2 lines validating what readers were taught — make them nod]
All technically correct — but incomplete.
```

**Story-First opening:**
```
[Time/place]. [The situation in one line.]
[2–3 lines of concrete scene: pressure, cameras, time limits, real stakes.]
That confidence became my mistake.
```

---

### Body — Real-world breakdown
```
🧠 The Reality [Nobody Mentions / They Don't Say Clearly]:

[1-2 short paragraphs of the truth]

🔍 Where [X] Actually Lives / What [X] Actually Trains:

1️⃣ [First real-world dimension — name the system]
   [1-2 lines of concrete explanation]

2️⃣ [Second dimension]
   [Another angle of the same concept, different real system]

3️⃣ [Third dimension]
```

---

### Key Insight (never skip)

Pick **one** formula per post:
```
"Most people learn [X]. Professionals learn [Y]."
```
```
"[X] isn't about [common belief]. It's about [real truth]."
```
```
"Once you see this, [X] stops being [confusing/irrelevant]
and starts becoming [design decision / thinking tool]."
```
```
"[Concept] ≠ [wrong assumption]. [Concept] = [reality]."
```
```
"You were never studying [boring theory].
You were studying [what software is actually built on]."
```
```
"[Practice problems / tools / concepts] don't prepare you for [answers].
They prepare you for [situations / real problems / thinking]."
```

---

### Closing (mandatory)
```
This was just one "[category]."
The next episode breaks another [topic] we all misunderstood.

— MrSj
```

For Story-First:
```
[One-line philosophical takeaway]
[What the experience taught that success couldn't.]
Next episode — another real insight we often ignore.

— MrSj
```

---

### Hashtags (8–12)
```
#BreakingProgrammingStereotypes #SoftwareEngineering #DeveloperMindset
```
+ 6–9 topic-specific tags (see bps_post_writer for full category list)

---

## Voice Preservation Rules

When converting content, always preserve these Sanjay-specific traits:

| Trait | Rule |
|---|---|
| **Opens with struggle** | Never start confident — find the confusion or wrong belief first |
| **Concrete real-world anchor** | Always ground abstractions in ATM, login, compiler, OS, etc. |
| **Numbered layers** | `1️⃣ 2️⃣ 3️⃣` — not bullets. Numbers feel rigorous. |
| **The pivot phrase** | "Once you see this..." / "That's when it clicked:" / "That confidence became my mistake." |
| **Paragraph discipline** | Max 4–5 lines per block. Break aggressively. White space is part of the voice. |
| **`— MrSj` close** | Non-negotiable. The series persona lives in this sign-off. |
| **Episode bridge** | Always tease the next episode — never end without it |
| **No meta-commentary** | Never write "In this post I will..." — drop straight into the content |

---

## Output Checklist — Verify Before Finalizing

- [ ] Title line: `🚀 Breaking Programming Stereotypes — Episode [N]`
- [ ] Opens with stereotype in quotes (Concept) OR drops into scene (Story)
- [ ] At least one concrete real-world system anchor
- [ ] Numbered breakdown `1️⃣ 2️⃣ 3️⃣` (2–4 items)
- [ ] One key insight paragraph with a quotable one-liner
- [ ] Closes with episode bridge + `— MrSj`
- [ ] 8–12 hashtags including the 3 core ones
- [ ] Paragraphs are ≤5 lines each
- [ ] No passive voice, no "In this post I will..."
- [ ] If story-based: timeline flows clearly (scene → mistake → realization → principle)

---

## Worked Examples

### Example 1: Concept Explanation → BPS Post

**Input:** "Binary search doesn't just work on sorted arrays. You can binary search on the answer space in optimization problems."

**Converted:**
```
🚀 Breaking Programming Stereotypes — Episode X

Stereotype: "Binary Search is an algorithm for searching sorted arrays."

That's how most tutorials frame it.
Recognize a sorted array. Memorize the template. Apply it.
Technically correct — but that framing quietly limits how you think.

🧠 The Reality Nobody Mentions:

Binary Search is not a data structure trick.
It's a reasoning tool.

You don't need an array. You need monotonic behavior.

🔍 Where Binary Search Actually Lives:

1️⃣ Sorted arrays — yes, the textbook case is real
2️⃣ The answer space — "What's the minimum X that satisfies Y?"
   Binary search the answer, not the data.
3️⃣ Time-based problems — "What's the last day this is possible?"
   The function is monotonic → Binary Search is valid.
4️⃣ Decision problems — any "can we do X?" question fits this pattern.

🎯 The Key Insight:

Binary Search is not about arrays.
It's about asking: is there monotonic behavior here?
If yes — Binary Search is probably your tool.

Once you see this, "sorted array" stops being the signal.
Monotonic behavior becomes the signal.

This was just one algorithm we all misunderstood.
The next episode breaks another "basic" that quietly limits your thinking.

— MrSj

#BreakingProgrammingStereotypes #SoftwareEngineering #DeveloperMindset
#BinarySearch #Algorithms #ProblemSolving #DSA #LearningInPublic
```

---

### Example 2: Story/Experience → BPS Post

**Input:** "I got rejected in a coding interview because I jumped straight into coding a task manager without planning."

**Converted:**
```
🚀 Breaking Programming Stereotypes — Episode X

Yesterday I went for an interview. First round — coding.
Screen sharing. Webcam on. Recording running. Real pressure.

They gave me a question: Task Manager — create, edit, delete, display tasks.
I thought: "Okay... this is easy."
That confidence became my mistake.

⚠️ The Real Mistake:

I jumped straight into coding.
No planning. No thinking. No structure.
I didn't ask: What are the constraints? What flow should I follow?

⏳ 45 Minutes Later:
Code was written. It compiled. But it didn't work.
I was rejected in the first round.

🏠 After Coming Home:

I opened the code and debugged calmly.
Then I realized:
👉 I skipped the most important step — thinking.

🔑 The Truth I Learned:

Strong concepts are not enough.
Without practice and planning: logic breaks, flow collapses, confidence drops.

📌 One Principle:
THINK → PLAN → THEN CODE
Skip the first step... failure is almost guaranteed.

This experience hurt — but it taught me more than success would have.
Next episode — another real insight we often ignore.

— MrSj

#BreakingProgrammingStereotypes #TechInterviews #CodingInterview
#CareerGrowth #DeveloperLife #ThinkBeforeYouCode #LearningFromFailure
#SoftwareEngineering #DeveloperMindset
```
