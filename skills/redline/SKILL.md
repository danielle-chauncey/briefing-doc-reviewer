# Generate Redline

Build an annotated _REDLINE.docx with Word comments anchored to the relevant text.

## Instructions

When the user invokes this skill (after a review has been completed):

1. **Gather findings**: Pull violations and strategic suggestions from the current session context (the most recent review output).

2. **Build annotations JSON**: Create a JSON array where each entry has:
   ```json
   {
     "type": "VIOLATION" or "SUGGESTION",
     "target_text": "exact text passage from the document to anchor the comment",
     "comment": "the review finding",
     "section": "optional section name to narrow search"
   }
   ```

3. **Handle smart quotes and special characters**: The .docx file uses smart quotes (curly apostrophes/quotes) and en-dashes. Pandoc converts these to ASCII. When writing `target_text`, use the actual .docx characters:
   - Right single quote: ’ (not ASCII apostrophe)
   - En-dash: – (not double-hyphen)
   - If unsure, read the paragraph text directly from the .docx using python-docx to get exact characters.

4. **Write the JSON** to a temp file alongside the source doc.

5. **Run the redline writer**:
   ```
   python3 <plugin-dir>/scripts/redline_writer.py --input <source.docx> --annotations <findings.json>
   ```

6. **Check results**: If any annotations report NOT_FOUND, investigate the exact text in the .docx (smart quotes, special chars) and re-run with corrected target_text.

7. **Report**: Show the user the output path and insertion summary.

## Important

- Comments are prefixed with "VIOLATION:" or "SUGGESTION:" automatically by the script.
- Author defaults to "EBD Review" (configurable via `--author` flag).
- Output file is saved with `_REDLINE` suffix in the same directory as the source.
- If a redline already exists, running again overwrites it.

$ARGUMENTS: (none required — uses current session review context)
