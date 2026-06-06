# Executive Briefing Reviewer

A Claude Code plugin that reviews executive briefing documents for structural compliance and strategic quality. Validates against a configurable checklist, provides strategic suggestions, generates redlined .docx files with Word comments, and drafts handback messages for document owners.

```
/review [customer]
    │
    ├─→ Find .docx ─→ Pandoc convert ─→ Markdown
    │
    ├─→ Checklist validation ─→ Violations (structural/format)
    │
    ├─→ Strategic analysis ─→ Suggestions (impact/quality)
    │
    └─→ Present findings (violations first, then suggestions)

/redline
    │
    └─→ Build annotations JSON ─→ redline_writer.py ─→ _REDLINE.docx (Word comments)

/handback [customer]
    │
    └─→ Pull findings ─→ Group by severity ─→ Draft message (audience-matched)

/generate-briefing [customer]
    │
    └─→ Structure content ─→ template_writer.py ─→ Formatted .docx
```

## What This Does

Reviews executive briefing documents prepared for senior leadership meetings. Catches structural violations (missing fields, format errors, scripted language) and provides strategic suggestions (ask quality, competitive positioning, outcome specificity). Generates redlined .docx files with Word comments anchored to exact text, and drafts concise handback messages for document owners.

Built for a workflow where:
1. An account team drafts a briefing doc for a senior executive meeting
2. A reviewer validates it against a checklist and strategic guide
3. Findings are delivered as Word comments (redline) and a short message (handback)
4. The account team revises and resubmits

## Prerequisites

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) installed
- Python 3.8+
- `python-docx` and `lxml` (`pip install python-docx lxml`)
- `pandoc` (for .docx to markdown conversion)

## Quick Start

1. Clone this repo:
   ```bash
   git clone https://github.com/dcchaun/executive-briefing-reviewer.git
   ```

2. Install Python dependencies:
   ```bash
   pip install python-docx lxml
   ```

3. Install the plugin locally in Claude Code:
   ```
   /plugin install --dir ~/executive-briefing-reviewer
   ```

4. Navigate to your briefing docs directory and review a doc:
   ```
   /executive-briefing-reviewer:review Acme Corp
   ```

5. Generate the redline:
   ```
   /executive-briefing-reviewer:redline
   ```

6. Draft the handback:
   ```
   /executive-briefing-reviewer:handback Acme Corp
   ```

## Skills

| Skill | Purpose |
|-------|---------|
| `review` | Full checklist + strategic review of a briefing doc |
| `redline` | Generate _REDLINE.docx with Word comments from review findings |
| `handback` | Draft a message to the document owner (severity-grouped, audience-matched) |
| `compare` | Diff two versions of a doc and categorize changes |
| `format` | Restructure raw content into the template layout |
| `generate-briefing` | Generate a formatted .docx from structured content |

## How It Works

### Review
1. Finds the most recent .docx for the customer in your docs directory
2. Converts to markdown via pandoc
3. Validates every section against `supporting-files/checklist.md`
4. Analyzes against `supporting-files/strategic-review-guide.md`
5. Presents violations first (by section), then strategic suggestions
6. References specific document text for each finding

### Redline
1. Takes review findings from the current session
2. Maps each finding to exact text in the .docx (handling smart quotes, en-dashes)
3. Runs `redline_writer.py` to insert Word comments at each location
4. Outputs a `_REDLINE.docx` with comments prefixed VIOLATION: or SUGGESTION:

### Handback
1. Groups findings by severity (must fix, should fix, consider)
2. Matches tone to audience (senior: blockers only; working-level: more detail)
3. Drafts a concise message ready for email/chat

## File Structure

```
executive-briefing-reviewer/
├── .claude-plugin/
│   └── plugin.json              ← Plugin metadata
├── skills/
│   ├── review/SKILL.md          ← Review workflow
│   ├── redline/SKILL.md         ← Redline generation
│   ├── handback/SKILL.md        ← Handback drafting
│   ├── compare/SKILL.md         ← Version comparison
│   ├── format/SKILL.md          ← Template formatting
│   └── generate-briefing/SKILL.md ← .docx generation
├── supporting-files/
│   ├── checklist.md             ← Structural validation criteria
│   └── strategic-review-guide.md ← Strategic analysis criteria
├── scripts/
│   ├── redline_writer.py        ← Inserts Word comments into .docx
│   └── template_writer.py       ← Generates briefing .docx from JSON
├── templates/
│   └── (your .docx template)
├── examples/
│   └── sample-review-output.md
├── README.md
├── CLAUDE.md
└── SETUP.md
```

## Customization

This plugin is designed to be forked and adapted to your organization's briefing format.

| File | What to customize |
|------|-------------------|
| `supporting-files/checklist.md` | Add/remove validation criteria for your template |
| `supporting-files/strategic-review-guide.md` | Adjust strategic analysis dimensions |
| `skills/review/SKILL.md` | Change review behavior, executive preferences, field requirements |
| `skills/handback/SKILL.md` | Adjust tone, length, audience defaults |
| `templates/` | Add your organization's .docx template |

### Adapting the Checklist

The checklist is a markdown file with checkboxes organized by document section. To adapt it:
1. Map your template's sections (Meeting Logistics, Attendees, Objectives, etc.)
2. Define required fields per section
3. Mark optional items with "optional" or "do not flag"
4. The review skill only reports violations, never passing items

### Adapting the Strategic Guide

The strategic guide defines qualitative analysis dimensions. Common dimensions:
- Talking point specificity (generic vs. customer-specific)
- Outcome distinctness (overlapping vs. differentiated goals)
- Ask quality (vague vs. measurable, directed at the right person)
- Competitive positioning (named but not countered)
- Proof point relevance (industry-matched, metrics-backed)

## Tips

- **Review depth scales with doc quality.** A well-structured doc gets fewer findings.
- **Redline first, handback second.** The redline has detail. The handback highlights what blocks finalization.
- **Iterate without penalty.** After revisions, run `/compare` then `/review`. Only current-state issues are flagged.
- **The template is yours.** This repo ships without a template .docx because every organization's format is different. Drop yours in `templates/` and update the script paths.

## License

MIT
