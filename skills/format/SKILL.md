# Format to Template

Restructure raw briefing content into the canonical template layout.

## Instructions

When the user provides raw content (pasted text, draft markdown, or a rough .docx):

1. **Identify sections**: Map the raw content to template sections:
   - Meeting Logistics
   - Attendee Background
   - Company Profile
   - Meeting Objectives (Outcomes, Talking Points, Asks)
   - Account Background
   - Appendix

2. **Restructure**: Place content in the correct sections with proper tagged field labels.

3. **Preserve original text exactly**. Do not paraphrase, add editorial commentary, or change wording. Reorganize and tag; don't rewrite.

4. **Flag ambiguous placement**: When content could belong in multiple sections, ask the user which section owns it rather than deciding unilaterally.

5. **Apply formatting rules**:
   - Outcome statements start with a verb
   - Talking points: max 2-3 per outcome for a 30-minute meeting. Flag excess and ask to prioritize.
   - Bold names and titles
   - No links, logos, or embedded images

6. **Output** cleaned markdown that the user can paste into the template .docx manually.

## Important

- This skill outputs markdown for reference only. It does not generate .docx files (use `/generate-briefing` for that).
- When appendices contain overlapping content, flag the duplication and recommend consolidation, but confirm with the user.
- Insert bracketed placeholders for any required fields that are missing from the raw content.

$ARGUMENTS: Customer name or pasted content
