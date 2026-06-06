# Prep Handback

Draft a concise message to the document owner summarizing what needs to be fixed.

## Instructions

When the user invokes this skill with a customer name:

1. **Pull findings**: Get violations and suggestions from the most recent review (session context).

2. **Group by severity**:
   - **Must fix** — structural violations (missing fields, format errors)
   - **Should fix** — weaker violations (typos, minor format issues)
   - **Consider** — strategic suggestions

3. **Draft the message**:
   - Match the audience. Senior recipient: blockers only, no nit-picks, no template jargon. Working-level: can include more detail.
   - Keep short. 5-7 lines for senior, 10-15 for working-level. Let the redline speak for the detail.
   - Concise and collegial. No internal process language.
   - Only include questions that actually need answers before the doc can be finalized.

4. **Present** the draft to the user for approval/editing before they send.

## Important

- Default to senior-audience tone unless the user specifies otherwise.
- If a redline was generated, reference it: "Full comments are in the redline."
- Do not include every finding. Prioritize what blocks finalization.

$ARGUMENTS: Customer name
