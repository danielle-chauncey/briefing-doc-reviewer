# Compare Versions

Diff two versions of a briefing doc and categorize what changed.

## Instructions

When the user invokes this skill with a customer name:

1. **Find versions**: Locate the two most recent .docx versions for this customer (by version number or modification date). Skip temp files and `_REDLINE` files.

2. **Convert both** to markdown using pandoc.

3. **Diff section by section**. Categorize changes as:
   - **Addressed** — a previously flagged issue has been fixed
   - **New content** — material added that wasn't in the prior version
   - **Removed** — content that was present but is now gone
   - **Unchanged issues** — violations from prior review that remain unfixed
   - **New issues** — problems introduced in the new version

4. **Cross-reference**: If a prior review exists in session context, check each prior violation against the current version.

5. **Present** the diff summary organized by category.

## Important

- Only flag issues present in the current text. If something was fixed, acknowledge it and move on.
- When content was removed, note what's missing but don't assume it was wrong to remove.
- This is not a full re-review. It's a focused delta analysis.

$ARGUMENTS: Customer name
