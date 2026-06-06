# Generate Executive Briefing Doc

Generate a formatted .docx executive briefing document from structured content.

## Instructions

When the user invokes this skill with a customer name or file path:

1. **Find the content**. Check (in order):
   - Session context (if a review was just completed and content is in conversation)
   - A cleaned markdown file in the customer's folder
   - The original .docx converted to markdown

2. **Structure into JSON** for `template_writer.py`:
   ```json
   {
     "customer_name": "...",
     "title": "Briefing Doc for [Executive] | [Customer]",
     "meeting_logistics": {
       "date_time_format": "...",
       "who_requested": "...",
       "contacts": "..."
     },
     "attendee_background": "...",
     "company_profile": "...",
     "meeting_objectives": "...",
     "account_background": {
       "summary": "..."
     },
     "appendix": "..."
   }
   ```

3. **Write the JSON** to a temp file and run:
   ```
   python3 <plugin-dir>/scripts/template_writer.py --input <temp.json> --output "<output-path>.docx"
   ```

4. **Report** the output path to the user.

## Important

- Preserve all original text exactly. Do not paraphrase, rewrite, or add editorial content.
- If content is missing for a required field, insert a bracketed placeholder (e.g., `[TBD]`) rather than omitting the field.
- The template_writer.py script must be configured for your specific template structure. Run `--inspect` to see the table mapping.

$ARGUMENTS: Customer name or path to source file
