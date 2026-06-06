#!/usr/bin/env python3
"""
redline_writer.py — Insert Word comments (redline annotations) into executive briefing .docx files.

Opens a source .docx, searches for target text passages, and attaches Word comments
at those locations. Saves to a new file with _REDLINE suffix.

Usage:
    python3 redline_writer.py --input doc.docx --annotations findings.json
    python3 redline_writer.py --input doc.docx --annotations findings.json --output doc_REDLINE.docx

Annotations JSON format:
    [
        {
            "type": "VIOLATION",
            "target_text": "text passage to find in the document",
            "comment": "The review comment to attach",
            "section": "optional section name to narrow search"
        }
    ]

Requirements:
    pip install python-docx lxml
"""

import argparse
import copy
import json
import sys
from datetime import datetime
from pathlib import Path

try:
    from docx import Document
    from docx.opc.part import Part
    from docx.opc.constants import RELATIONSHIP_TYPE as RT, CONTENT_TYPE as CT
    from docx.opc.packuri import PackURI
    from docx.oxml.ns import qn, nsmap
    from docx.oxml import OxmlElement
    from lxml import etree
except ImportError:
    print("ERROR: python-docx and lxml are required.")
    print("Install with: pip install python-docx lxml")
    sys.exit(1)


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

SCRIPT_DIR = Path(__file__).resolve().parent

# Word namespace URIs
WML_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W14_NS = "http://schemas.microsoft.com/office/word/2010/wordml"
W15_NS = "http://schemas.microsoft.com/office/word/2012/wordml"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"

COMMENTS_URI = "/word/comments.xml"
COMMENTS_CONTENT_TYPE = CT.WML_COMMENTS
COMMENTS_REL_TYPE = RT.COMMENTS

# Default author for review comments
DEFAULT_AUTHOR = "EBD Review"


# ---------------------------------------------------------------------------
# Comments Part Management
# ---------------------------------------------------------------------------

class CommentsPart:
    """Manages the word/comments.xml part in a .docx package."""

    def __init__(self, document):
        self.document = document
        self.part = document.part
        self._comments_part = None
        self._comments_element = None
        self._next_id = 0
        self._initialize()

    def _initialize(self):
        """Find or create the comments.xml part."""
        # Check if comments part already exists
        for rel in self.part.rels.values():
            if rel.reltype == COMMENTS_REL_TYPE:
                self._comments_part = rel.target_part
                self._comments_element = self._comments_part._element
                # Find the max existing comment ID
                for comment in self._comments_element.findall(qn('w:comment')):
                    cid = int(comment.get(qn('w:id'), '0'))
                    if cid >= self._next_id:
                        self._next_id = cid + 1
                return

        # Create new comments part
        self._comments_element = self._create_comments_element()
        comments_part_name = PackURI(COMMENTS_URI)

        # Create the part using the package's part factory
        from docx.opc.part import Part as OpcPart
        self._comments_part = OpcPart(
            comments_part_name,
            COMMENTS_CONTENT_TYPE,
            etree.tostring(self._comments_element, xml_declaration=True, encoding='UTF-8', standalone=True),
            self.part.package
        )

        # Add relationship from document part to comments part
        self.part.relate_to(self._comments_part, COMMENTS_REL_TYPE)

    def _create_comments_element(self):
        """Create the root <w:comments> element."""
        comments = etree.Element(
            qn('w:comments'),
            nsmap={
                'w': WML_NS,
                'r': R_NS,
                'w14': W14_NS,
            }
        )
        return comments

    def add_comment(self, comment_text, author=DEFAULT_AUTHOR, initials="ER",
                    date=None):
        """
        Add a comment to the comments.xml part.
        Returns the comment ID (int) for use in commentRangeStart/End/Reference.
        """
        comment_id = self._next_id
        self._next_id += 1

        if date is None:
            date = datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")

        # Create <w:comment> element
        comment_elem = OxmlElement('w:comment')
        comment_elem.set(qn('w:id'), str(comment_id))
        comment_elem.set(qn('w:author'), author)
        comment_elem.set(qn('w:initials'), initials)
        comment_elem.set(qn('w:date'), date)

        # Add paragraph inside the comment with the text
        comment_para = OxmlElement('w:p')
        comment_run = OxmlElement('w:r')
        comment_text_elem = OxmlElement('w:t')
        comment_text_elem.text = comment_text
        comment_text_elem.set(qn('xml:space'), 'preserve')
        comment_run.append(comment_text_elem)
        comment_para.append(comment_run)
        comment_elem.append(comment_para)

        self._comments_element.append(comment_elem)

        # Update the part's blob with the new XML
        self._comments_part._blob = etree.tostring(
            self._comments_element,
            xml_declaration=True,
            encoding='UTF-8',
            standalone=True
        )

        return comment_id


# ---------------------------------------------------------------------------
# Text Search in Document
# ---------------------------------------------------------------------------

def find_target_in_paragraphs(paragraphs, target_text):
    """
    Search paragraphs for target_text. Returns a list of (paragraph, run_indices)
    where run_indices are the runs that contain the target text.

    Uses a concatenation approach: joins all run texts, finds the target substring,
    then maps back to the individual runs.
    """
    results = []

    for para in paragraphs:
        if not para.runs:
            continue

        # Concatenate all run texts
        full_text = ''.join(run.text for run in para.runs)

        # Try exact match first
        start_pos = full_text.find(target_text)
        if start_pos == -1:
            # Try substring match (first 50 chars)
            short_target = target_text[:50] if len(target_text) > 50 else target_text
            start_pos = full_text.find(short_target)
            if start_pos == -1:
                continue

        end_pos = start_pos + len(target_text) if full_text.find(target_text) != -1 else start_pos + len(target_text[:50])

        # Map character positions back to runs
        run_starts = []
        char_offset = 0
        for i, run in enumerate(para.runs):
            run_start = char_offset
            run_end = char_offset + len(run.text)
            run_starts.append((run_start, run_end, i))
            char_offset = run_end

        # Find which runs are covered by [start_pos, end_pos)
        affected_runs = []
        for run_start, run_end, run_idx in run_starts:
            if run_end > start_pos and run_start < end_pos:
                affected_runs.append(run_idx)

        if affected_runs:
            results.append((para, affected_runs))

    return results


def find_target_in_document(document, target_text, section=None):
    """
    Search the entire document for target_text.
    Searches body paragraphs and all table cells.

    Returns the first match as (paragraph, run_indices) or None.
    """
    # Search body paragraphs first
    results = find_target_in_paragraphs(document.paragraphs, target_text)
    if results:
        return results[0]

    # Search table cells
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                results = find_target_in_paragraphs(cell.paragraphs, target_text)
                if results:
                    return results[0]

    # If still not found, try shorter substring (first 30 chars)
    if len(target_text) > 30:
        short_target = target_text[:30]
        results = find_target_in_paragraphs(document.paragraphs, short_target)
        if results:
            return results[0]
        for table in document.tables:
            for row in table.rows:
                for cell in row.cells:
                    results = find_target_in_paragraphs(cell.paragraphs, short_target)
                    if results:
                        return results[0]

    return None


# ---------------------------------------------------------------------------
# Comment Insertion into Document Body XML
# ---------------------------------------------------------------------------

def insert_comment_markers(paragraph, run_indices, comment_id):
    """
    Insert commentRangeStart, commentRangeEnd, and commentReference markers
    around the specified runs in the paragraph.

    The XML structure becomes:
        <w:commentRangeStart w:id="N"/>
        <w:r>...(target text runs)...</w:r>
        <w:commentRangeEnd w:id="N"/>
        <w:r><w:rPr><w:rStyle w:val="CommentReference"/></w:rPr><w:commentReference w:id="N"/></w:r>
    """
    p_elem = paragraph._p
    runs = paragraph.runs

    if not run_indices:
        return False

    first_run_idx = run_indices[0]
    last_run_idx = run_indices[-1]

    # Get the actual run elements
    first_run_elem = runs[first_run_idx]._r
    last_run_elem = runs[last_run_idx]._r

    # Create commentRangeStart
    range_start = OxmlElement('w:commentRangeStart')
    range_start.set(qn('w:id'), str(comment_id))

    # Create commentRangeEnd
    range_end = OxmlElement('w:commentRangeEnd')
    range_end.set(qn('w:id'), str(comment_id))

    # Create commentReference run
    ref_run = OxmlElement('w:r')
    ref_rPr = OxmlElement('w:rPr')
    ref_style = OxmlElement('w:rStyle')
    ref_style.set(qn('w:val'), 'CommentReference')
    ref_rPr.append(ref_style)
    ref_run.append(ref_rPr)
    ref_elem = OxmlElement('w:commentReference')
    ref_elem.set(qn('w:id'), str(comment_id))
    ref_run.append(ref_elem)

    # Insert commentRangeStart before the first affected run
    first_run_elem.addprevious(range_start)

    # Insert commentRangeEnd after the last affected run
    last_run_elem.addnext(range_end)

    # Insert commentReference run after the commentRangeEnd
    range_end.addnext(ref_run)

    return True


# ---------------------------------------------------------------------------
# Main Redline Logic
# ---------------------------------------------------------------------------

def add_redline_comments(input_path, annotations, output_path=None, author=DEFAULT_AUTHOR):
    """
    Open a .docx file and insert Word comments at specified text locations.

    Args:
        input_path: Path to the source .docx file
        annotations: List of dicts with keys: type, target_text, comment, section (optional)
        output_path: Path for output file (default: input with _REDLINE suffix)
        author: Author name for comments

    Returns:
        Path to the output file, and a summary of results
    """
    input_path = Path(input_path)
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    if output_path is None:
        stem = input_path.stem
        # Remove existing _REDLINE suffix if present
        if stem.endswith("_REDLINE"):
            stem = stem[:-8]
        output_path = input_path.parent / f"{stem}_REDLINE{input_path.suffix}"
    else:
        output_path = Path(output_path)

    # Open the document
    doc = Document(str(input_path))

    # Initialize the comments part
    comments_part = CommentsPart(doc)

    # Process each annotation
    results = []
    for i, annotation in enumerate(annotations):
        ann_type = annotation.get("type", "SUGGESTION")
        target_text = annotation.get("target_text", "")
        comment_text = annotation.get("comment", "")
        section = annotation.get("section")

        if not target_text or not comment_text:
            results.append({
                "index": i,
                "status": "SKIPPED",
                "reason": "Missing target_text or comment"
            })
            continue

        # Prefix comment with type
        full_comment = f"{ann_type}: {comment_text}"

        # Find the target text in the document
        match = find_target_in_document(doc, target_text, section)

        if match is None:
            results.append({
                "index": i,
                "status": "NOT_FOUND",
                "target_text": target_text[:60] + "..." if len(target_text) > 60 else target_text
            })
            continue

        paragraph, run_indices = match

        # Add comment to comments.xml
        comment_id = comments_part.add_comment(
            full_comment,
            author=author,
            initials=_get_initials(author)
        )

        # Insert markers in the document body
        success = insert_comment_markers(paragraph, run_indices, comment_id)

        if success:
            results.append({
                "index": i,
                "status": "INSERTED",
                "comment_id": comment_id,
                "target_text": target_text[:60] + "..." if len(target_text) > 60 else target_text
            })
        else:
            results.append({
                "index": i,
                "status": "FAILED",
                "reason": "Could not insert markers",
                "target_text": target_text[:60] + "..." if len(target_text) > 60 else target_text
            })

    # Save the document
    doc.save(str(output_path))

    return output_path, results


def _get_initials(author):
    """Get initials from author name."""
    parts = author.split()
    if len(parts) >= 2:
        return parts[0][0] + parts[-1][0]
    elif parts:
        return parts[0][:2]
    return "ER"


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Insert Word comments (redline annotations) into executive briefing .docx files"
    )
    parser.add_argument("--input", "-i", type=str, required=True,
                        help="Path to the source .docx file")
    parser.add_argument("--annotations", "-a", type=str, required=True,
                        help="Path to JSON file with annotations")
    parser.add_argument("--output", "-o", type=str, default=None,
                        help="Output .docx file path (default: input with _REDLINE suffix)")
    parser.add_argument("--author", type=str, default=DEFAULT_AUTHOR,
                        help=f"Author name for comments (default: '{DEFAULT_AUTHOR}')")

    args = parser.parse_args()

    # Validate input file
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"ERROR: Input file not found: {input_path}")
        sys.exit(1)

    # Load annotations
    annotations_path = Path(args.annotations)
    if not annotations_path.exists():
        print(f"ERROR: Annotations file not found: {annotations_path}")
        sys.exit(1)

    with open(annotations_path, 'r') as f:
        annotations = json.load(f)

    if not isinstance(annotations, list):
        print("ERROR: Annotations JSON must be a list of annotation objects")
        sys.exit(1)

    # Run the redline process
    output_path, results = add_redline_comments(
        input_path=input_path,
        annotations=annotations,
        output_path=args.output,
        author=args.author
    )

    # Print results
    print(f"\nRedline Results")
    print(f"{'='*60}")
    print(f"Input:  {input_path}")
    print(f"Output: {output_path}")
    print(f"Annotations: {len(annotations)}")
    print()

    inserted = sum(1 for r in results if r["status"] == "INSERTED")
    not_found = sum(1 for r in results if r["status"] == "NOT_FOUND")
    skipped = sum(1 for r in results if r["status"] == "SKIPPED")
    failed = sum(1 for r in results if r["status"] == "FAILED")

    print(f"  Inserted:  {inserted}")
    print(f"  Not found: {not_found}")
    print(f"  Skipped:   {skipped}")
    print(f"  Failed:    {failed}")
    print()

    # Show details for non-inserted items
    for r in results:
        if r["status"] != "INSERTED":
            print(f"  [{r['status']}] #{r['index']}: {r.get('reason', r.get('target_text', ''))}")

    if not_found > 0:
        print(f"\n  TIP: {not_found} annotation(s) could not find their target text.")
        print("  Check that target_text matches the document content exactly.")

    print(f"\nDone. Output saved to: {output_path}")


if __name__ == "__main__":
    main()
