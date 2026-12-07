# BPS Plugin for Claude Code
> Breaking Programming Stereotypes series by Sanjay R (@sanjayr005)

## File Structure

```
d:\linkedin-mcp-server\
├── CLAUDE.md                                      ← Auto-loaded project context
├── .claude\
│   └── commands\
│       ├── bps-write.md                           ← /bps-write slash command
│       ├── bps-convert.md                         ← /bps-convert slash command
│       └── bps-thumbnail.md                       ← /bps-thumbnail slash command
│
└── .agents\skills\
    ├── bps_post_writer\
    │   ├── SKILL.md                               ← New post writing rules
    │   └── resources\
    │       └── published_episodes.md              ← All Ep01–Ep14 verbatim
    ├── bps_content_converter\
    │   └── SKILL.md                               ← Content conversion rules
    ├── bps_thumbnail_rulebook\
    │   └── SKILL.md                               ← Thumbnail layout rules
    ├── bps_thumbnail_themes\
    │   └── SKILL.md                               ← Color themes by content type
    └── sanjay_linkedin_writer\
        └── SKILL.md                               ← General LinkedIn voice
```

---

## How to Use in Claude Code

### Step 1 — Open the project in Claude Code
Open `d:\linkedin-mcp-server` as the working directory. Claude Code will automatically
read `CLAUDE.md` on startup and load the BPS context.

### Step 2 — Use slash commands

#### Write a NEW episode from a topic or idea:
```
/bps-write Recursion is not just about calling a function inside itself
```
```
/bps-write Why most developers misuse try-catch blocks
```
```
/bps-write The real difference between concurrency and parallelism
```

#### Convert EXISTING content into a BPS episode:
```
/bps-convert [paste your article / notes / raw idea / outline here]
```

#### Generate a thumbnail design brief:
```
/bps-thumbnail recursion — how it actually manages memory
```
```
/bps-thumbnail Episode 15 — try-catch misuse
```

---

## What Each Command Does

| Command | Reads | Produces |
|---|---|---|
| `/bps-write` | `bps_post_writer/SKILL.md` + `published_episodes.md` | Full LinkedIn post + thumbnail recommendation |
| `/bps-convert` | `bps_content_converter/SKILL.md` + `published_episodes.md` | Full LinkedIn post + thumbnail recommendation |
| `/bps-thumbnail` | `bps_thumbnail_rulebook/SKILL.md` + `bps_thumbnail_themes/SKILL.md` | Complete design brief with hex values, layout, tagline |

---

## Rules the Plugin Enforces

- ✅ Always reads all 14 published episodes before generating (no duplicate stereotypes)
- ✅ Always uses the correct next episode number (Ep15 onwards)
- ✅ Always ends posts with `— MrSj`
- ✅ Always includes `#BreakingProgrammingStereotypes` as first hashtag
- ✅ Selects the right thumbnail layout (A/B/C) and color theme automatically

---

## Adding New Episodes After Publishing

When you publish a new episode:
1. Add the full post text to `published_episodes.md`
2. Update the "Last Published Episode" line in `CLAUDE.md`

That's it — the plugin will automatically use the updated reference on the next generation.
