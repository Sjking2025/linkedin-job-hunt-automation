---
name: BPS Thumbnail Themes
description: Select the correct color theme for a Breaking Programming Stereotypes thumbnail based on episode content. Matches visual palette to the episode's topic type and emotional tone.
---

## Overview

This Skill selects and defines the correct color theme for a Breaking Programming Stereotypes (BPS) thumbnail. It maps content categories (data flow, mindset shift, binary contrast, Linux, CS theory, etc.) to specific color palettes with exact hex values, layout types, and tagline formulas.

**Use this Skill** after identifying the episode topic and before designing the thumbnail. Always pair with the `BPS Thumbnail Rulebook` Skill for layout and typography rules.

## Core Principle

> **The base is always the same. The accent is what changes.**

Every BPS thumbnail shares:
- Background: Dark navy `#070B14` + blurred code-text texture
- Text: White (headline) + accent color (emphasis)
- Series badge: always Gold accent or White

**Only the accent + visual metaphor changes per episode** based on the content's emotional and intellectual tone.

---

## 🗺️ Theme Selection Decision Tree

```
Is the episode about FLOW / DATA MOVING through stages?
→ Theme 1: PIPELINE GOLD (Ep01 style)

Is the episode about a MENTAL SHIFT / LEARNING / MINDSET?
→ Theme 2: INSIGHT AMBER (Ep02 style)

Is the episode a BINARY: WRONG WAY vs RIGHT WAY?
→ Theme 3: CONTRAST SPLIT (Ep03 style — VS layout)

Is it about LINUX / TERMINAL / LOW-LEVEL systems?
→ Theme 4: TERMINAL GREEN

Is it about SERVER / API / BACKEND ARCHITECTURE?
→ Theme 5: SYSTEM NAVY BLUE

Is it about CS THEORY / ACADEMIC (TOC, Compiler)?
→ Theme 6: SCHOLAR PURPLE/GOLD

Is it about a MISTAKE / FAILURE / INTERVIEW REJECTION?
→ Theme 7: DANGER RED

Is it about CAREER / FRESHERS / SOFT SKILLS?
→ Theme 8: MINDSET AMBER

Is it about ALGORITHMS / DSA / CODING?
→ Theme 9: ALGORITHM ORANGE
```

---

## 🎨 Theme Palette Library

### Theme 1: PIPELINE GOLD *(Ep01 — Variables as Transport)*
**For:** Data flow, system architecture, APIs, transport/pipeline concepts

| Role | Color | Hex |
|---|---|---|
| Background | Dark navy | `#070B14` |
| Code texture | Orange/blue code chars | 12% opacity |
| Primary accent | Warm gold | `#FFB703` |
| Secondary accent | Teal | `#00D4AA` |
| Headline text | White | `#FFFFFF` |
| Accent text | Gold | `#FFB703` |
| Visual icons | Gold + Teal | |
| Bottom tagline | White bold | `#FFFFFF` |

**Layout type:** Layout A (Flow/Pipeline)  
**Visual:** Left-to-right flow with arrows between icon nodes  
**Bottom tagline style:** `MORE THAN JUST [WRONG ASSUMPTION]`

---

### Theme 2: INSIGHT AMBER *(Ep02 — Stop Memorizing, Start Thinking)*
**For:** Learning philosophy, mental models, practice/thinking mindset, education reframes

| Role | Color | Hex |
|---|---|---|
| Background | Dark navy | `#070B14` |
| Primary accent | Orange-gold | `#FF8C00` |
| Secondary accent | Amber | `#FFB703` |
| Headline text | White (top line) | `#FFFFFF` |
| Emphasis headline | Gold | `#FFB703` |
| Sub-headline | White 80% | `rgba(255,255,255,0.8)` |
| Bottom tagline | White bold | `#FFFFFF` |

**Layout type:** Layout B (Concept Journey)  
**Visual:** Left object → transformation icons → right outcome (puzzle/brain/gears)  
**Bottom tagline style:** `[THING] TRAIN YOUR [MIND/SKILL], NOT YOUR [WRONG METRIC]`

---

### Theme 3: CONTRAST SPLIT *(Ep03 — Debugging: Novice vs Pro)*
**For:** Any binary misconception — wrong way vs right way, novice vs pro

| Role | Color | Hex |
|---|---|---|
| Background | Dark navy | `#070B14` |
| Left side accent (WRONG) | Orange-Red | `#FF6B00` |
| Right side accent (RIGHT) | Electric Blue | `#0099CC` |
| VS text | White or Gold | `#FFFFFF` |
| Left label ("NOVICE") | Orange | `#FF6B00` |
| Right label ("PRO") | Blue-Teal | `#00B4D8` |
| Bottom tagline | White bold | `#FFFFFF` |

**Layout type:** Layout C (VS / Comparison Split — UNIQUE to binary episodes)  
**Visual:** Left panel (wrong approach icon) | VS center | Right panel (right approach icon)  
**Bottom tagline style:** `TRACE THE [RIGHT THING], NOT JUST THE [WRONG THING]`  

> **Note:** This is the only layout where the canvas is split 50/50. Use ONLY for binary concepts.

---

### Theme 4: TERMINAL GREEN *(Linux, Shell, Low-level, DevOps)*
**For:** Linux, bash, OS, processes, memory, terminal concepts

| Role | Color | Hex |
|---|---|---|
| Background | Near-black | `#050505` |
| Primary accent | Bright terminal green | `#00FF41` |
| Secondary | Dimmed green | `#00C132` |
| Headline | White | `#FFFFFF` |
| Code elements | Green `>_` cursor | |
| Bottom tagline | Green or White | |

**Layout type:** Layout B with terminal/code visual  
**Example episode:** Ep11 — Linux

---

### Theme 5: SYSTEM NAVY BLUE *(Servers, APIs, MCP, Architecture)*
**For:** Backend, servers, APIs, system design, AI architecture

| Role | Color | Hex |
|---|---|---|
| Background | Deep navy | `#0D1B2A` |
| Primary accent | Electric blue | `#3A86FF` |
| Secondary accent | Cyan | `#00B4D8` |
| Headline | White | `#FFFFFF` |
| Diagram icons | Blue arrows, boxes | |
| Bottom tagline | White or Cyan | |

**Layout type:** Layout A (flow/architecture diagram)  
**Example episode:** Ep12 — MCP Servers

---

### Theme 6: SCHOLAR PURPLE/GOLD *(CS Theory, TOC, Compiler, Academia)*
**For:** Theory of Computation, Compiler Design, formal CS, academic-to-real mapping

| Role | Color | Hex |
|---|---|---|
| Background | Deep indigo | `#1A0A2E` |
| Primary accent | Bright gold | `#FFD60A` |
| Secondary accent | Lavender | `#C77DFF` |
| Headline | White | `#FFFFFF` |
| Numbered items | Gold | |
| Bottom tagline | Gold or White | |

**Layout type:** Layout A with 4-node mapping (abstract → real)  
**Example episode:** Ep10 — TOC & Compiler Design

---

### Theme 7: DANGER RED *(Mistakes, Failures, Rejections, Anti-patterns)*
**For:** Interview failures, wrong approach stories, anti-patterns, debugging disasters

| Role | Color | Hex |
|---|---|---|
| Background | Near-black charcoal | `#0F0F0F` |
| Primary accent | Vivid red | `#FF3333` |
| Secondary | Dark red | `#CC0000` |
| Headline | White | `#FFFFFF` |
| Warning elements | Red | |
| Bottom tagline | White bold | |

**Layout type:** Layout B (story timeline journey) or Layout C (wrong vs right)  
**Example episode:** Ep14 — THINK Before You CODE

---

### Theme 8: MINDSET AMBER *(Career, Freshers, Soft Skills, Growth)*
**For:** Career advice, interview strategy, fresher mindset, developer growth

| Role | Color | Hex |
|---|---|---|
| Background | Dark warm brown | `#1A1200` |
| Primary accent | Amber | `#FFB703` |
| Secondary accent | Warm gold | `#D4A017` |
| Headline | White | `#FFFFFF` |
| Bottom tagline | Amber or White | |

**Layout type:** Layout B (mindset shift journey)  
**Example episode:** Ep13 — Freshers & Companies

---

### Theme 9: ALGORITHM ORANGE *(DSA, LeetCode mindset, Problem-solving philosophy)*
**For:** Algorithm concepts as thinking tools, DSA philosophy, problem-solving gym

| Role | Color | Hex |
|---|---|---|
| Background | Very dark charcoal | `#0D0D0D` |
| Primary accent | Electric orange | `#FF6B00` |
| Secondary accent | Bright yellow | `#FFD500` |
| Headline | White | `#FFFFFF` |
| Bottom tagline | Orange or White | |

**Layout type:** Layout B with brain/training visual  
**Example episode:** Ep09 — LeetCode: The Thinking Gym

---

## 🆕 How to Create a New Theme

1. Identify the **emotional tone**: discovery, transformation, danger, depth, authority
2. Keep **background always dark navy or near-black**
3. Pick **one dominant accent** (≤60% of visual)
4. Pick **one supporting accent** (≤20% of visual, no competition)
5. Choose **Layout A, B, or C** based on post structure
6. Write a **bottom tagline** (≤8 words, ALL CAPS contrast)
7. Name it: `[DESCRIPTOR] [COLOR]` and document it above

---

## 📑 Quick Reference Table

| Theme | Accent | Layout | For |
|---|---|---|---|
| Pipeline Gold | Gold + Teal | Flow (A) | Data flow, transport concepts |
| Insight Amber | Orange + Gold | Journey (B) | Mental models, learning |
| Contrast Split | Orange + Blue | VS (C) | Binary: wrong vs right |
| Terminal Green | Bright Green | Journey (B) | Linux, OS, terminal |
| System Navy Blue | Electric Blue | Flow (A) | Servers, APIs, architecture |
| Scholar Purple/Gold | Purple + Gold | Flow (A) | CS theory, academic |
| Danger Red | Red | Journey (B) | Mistakes, failures |
| Mindset Amber | Amber | Journey (B) | Career, freshers |
| Algorithm Orange | Orange | Journey (B) | DSA, LeetCode mindset |
