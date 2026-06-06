# Review Executive Briefing Doc

Review an executive briefing document against the structural checklist and strategic review guide.

## Instructions

When the user invokes this skill with a customer name or file path:

1. **Find the doc**: Search the docs directory for the most recent .docx matching the customer name. Prefer files with review-ready indicators in the filename (e.g., version numbers). Skip temp files (`~$*`) and `_REDLINE` files.

2. **Convert**: Run `pandoc <file> -t markdown --wrap=none` to get readable text.

3. **Load reference materials**: Read these files from the plugin's `supporting-files/` directory:
   - `checklist.md` — structural/format validation criteria
   - `strategic-review-guide.md` — strategic analysis criteria

4. **Checklist compliance**: Validate each section of the document against the checklist. Report only violations. Skip items marked "optional" or "do not flag."

5. **Strategic review**: Analyze against the strategic review guide. Report suggestions separately from violations.

6. **Present**: Violations first (organized by checklist section), then strategic suggestions. Reference specific document text.

## Key Rules

### Executive Preferences
- The executive does not want to be scripted. Talking points give them the points to land, not first-person dialogue.
- Flag any scripted language ("[Executive] to say...", "We're excited...", "I'd like to...") and provide a third-person rewrite suggestion.
- Talking points must start with a verb (after any numbering) and be written in third person.

### Review Behavior
- Be a peer reviewer, not an auditor. Direct and concise.
- Reference specific text from the document when discussing issues.
- Never guess or infer information not explicitly stated. If a required field is missing, insert a bracketed placeholder.
- Do not rewrite the document owner's content. Reorganize and tag; don't rewrite.
- When the user iterates across multiple passes, only flag issues present in the current text. Never carry forward findings from a prior version.
- When talking points need significant revision, offer an AI prompt the document owner can use to self-service the rewrite.

### Required Tagged Fields
These fields are always required in the Account Summary section (even if N/A): `[Platform Usage]`, `[Commercial Terms]`, `[Issues/Concerns]`, `[Competitive Landscape]`, `[Partner]`. Adapt these to match your template's required fields. If a field is entirely absent, flag as violation.

$ARGUMENTS: Customer name or path to .docx file
