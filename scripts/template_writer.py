#!/usr/bin/env python3
"""
template_writer.py — Generate executive briefing .docx files from structured data.

Opens a template .docx, maps content into the correct table cells while
preserving formatting, and saves to a new file.

Usage:
    python3 template_writer.py --inspect              # Print template table structure
    python3 template_writer.py --input data.json      # Generate from JSON input
    python3 template_writer.py --input data.json --output "Briefing Doc_Customer.docx"

The --inspect command maps your template's table structure so you can see which
cells to target. Adapt the fill_template() function to match your template layout.

Requirements:
    pip install python-docx
"""

import argparse
import json
import sys
from pathlib import Path

try:
    from docx import Document
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
except ImportError:
    print("ERROR: python-docx is required. Install with: pip install python-docx")
    sys.exit(1)


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent
TEMPLATE_PATH = PROJECT_DIR / "templates" / "template.docx"


# ---------------------------------------------------------------------------
# Template Inspector
# ---------------------------------------------------------------------------

def inspect_template(template_path: Path):
    """
    Print the table structure of the template .docx.
    Use this to understand your template layout before writing the fill logic.
    """
    doc = Document(str(template_path))

    print(f"\nTemplate: {template_path.name}")
    print(f"Tables found: {len(doc.tables)}")
    print("=" * 70)

    for t_idx, table in enumerate(doc.tables):
        print(f"\nTABLE {t_idx}: {len(table.rows)} rows x {len(table.columns)} columns")
        print("-" * 70)
        for r_idx, row in enumerate(table.rows):
            for c_idx, cell in enumerate(row.cells):
                text = cell.text.strip()[:80]
                if text:
                    print(f"  Row {r_idx}, Col {c_idx}: {text}")

    # Also check paragraphs outside tables
    print(f"\nParagraphs outside tables: {len(doc.paragraphs)}")
    for i, para in enumerate(doc.paragraphs):
        if para.text.strip():
            print(f"  Para {i}: {para.text.strip()[:80]}")


# ---------------------------------------------------------------------------
# Cell Content Replacement
# ---------------------------------------------------------------------------

def set_cell_text(cell, text):
    """
    Replace cell text while preserving the formatting of the first run.
    Handles multi-paragraph content (split on newlines).
    """
    paragraphs = cell.paragraphs
    if not paragraphs:
        return

    # Get base formatting from first paragraph/run
    first_para = paragraphs[0]
    base_fmt = None
    if first_para.runs:
        base_fmt = first_para.runs[0].font

    # Clear existing content
    for para in paragraphs:
        p_elem = para._p
        for child in list(p_elem):
            if child.tag.endswith('}r'):
                p_elem.remove(child)

    # Split new text into lines
    lines = text.split('\n')

    # Set first line in existing first paragraph
    if lines:
        run = first_para.add_run(lines[0])

    # Add subsequent lines as new paragraphs
    for line in lines[1:]:
        new_para = cell.add_paragraph()
        new_para.add_run(line)


def set_cell_with_bold(cell, text):
    """
    Set cell content with mixed formatting.
    Text wrapped in **double asterisks** is rendered bold.
    """
    import re
    paragraphs = cell.paragraphs
    if not paragraphs:
        return

    # Clear existing
    for para in paragraphs:
        p_elem = para._p
        for child in list(p_elem):
            if child.tag.endswith('}r'):
                p_elem.remove(child)

    lines = text.split('\n')
    bold_pattern = re.compile(r'\*\*(.+?)\*\*')

    for i, line in enumerate(lines):
        para = paragraphs[0] if i == 0 else cell.add_paragraph()
        parts = bold_pattern.split(line)
        for j, part in enumerate(parts):
            if not part:
                continue
            run = para.add_run(part)
            if j % 2 == 1:
                run.bold = True


# ---------------------------------------------------------------------------
# Template Fill Logic
# ---------------------------------------------------------------------------

def fill_template(data: dict, template_path: Path = TEMPLATE_PATH,
                  output_path: Path = None):
    """
    Fill the template with structured data.

    IMPORTANT: This function must be adapted to your specific template's
    table layout. Run --inspect first to understand the structure, then
    map data fields to specific table rows/cells.

    The example below assumes a simple layout:
      Table 0: Meeting logistics + attendees + objectives + account background
    """
    if not template_path.exists():
        print(f"ERROR: Template not found at {template_path}")
        print("Run --inspect to verify your template path, or place your template in templates/")
        sys.exit(1)

    doc = Document(str(template_path))

    if not doc.tables:
        print("ERROR: No tables found in template. This script expects a table-based layout.")
        sys.exit(1)

    table = doc.tables[0]
    customer = data.get("customer_name", "Customer")

    # --- ADAPT THIS SECTION TO YOUR TEMPLATE ---
    # Example mapping (your row/cell indices will differ):
    #
    # set_cell_text(table.rows[1].cells[1], data["meeting_logistics"]["date_time_format"])
    # set_cell_text(table.rows[2].cells[1], data["meeting_logistics"]["who_requested"])
    # set_cell_with_bold(table.rows[5].cells[1], data["attendee_background"])
    # set_cell_text(table.rows[6].cells[1], data["company_profile"])
    # set_cell_with_bold(table.rows[8].cells[1], data["meeting_objectives"])
    # set_cell_text(table.rows[10].cells[1], data["account_background"]["summary"])
    #
    # For now, print a message showing what would be filled:
    print(f"\nTemplate fill for: {customer}")
    print("-" * 50)
    for key, value in data.items():
        if isinstance(value, dict):
            for k, v in value.items():
                print(f"  {key}.{k}: {str(v)[:60]}...")
        else:
            print(f"  {key}: {str(value)[:60]}...")

    # Save
    if output_path is None:
        output_path = SCRIPT_DIR / f"Briefing Doc_{customer}_generated.docx"

    doc.save(str(output_path))
    print(f"\nSaved to: {output_path}")
    return output_path


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Generate executive briefing .docx from structured JSON data"
    )
    parser.add_argument("--inspect", action="store_true",
                        help="Print template table structure")
    parser.add_argument("--input", "-i", type=str,
                        help="Path to JSON input file")
    parser.add_argument("--output", "-o", type=str, default=None,
                        help="Output .docx file path")
    parser.add_argument("--template", type=str, default=str(TEMPLATE_PATH),
                        help=f"Template .docx path (default: {TEMPLATE_PATH})")

    args = parser.parse_args()
    template_path = Path(args.template)

    if args.inspect:
        if not template_path.exists():
            print(f"ERROR: Template not found: {template_path}")
            print("Place your template .docx in the templates/ directory.")
            sys.exit(1)
        inspect_template(template_path)
        return

    if not args.input:
        parser.print_help()
        print("\nRun with --inspect to see your template structure.")
        print("Run with --input data.json to generate a document.")
        sys.exit(0)

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"ERROR: Input file not found: {input_path}")
        sys.exit(1)

    with open(input_path, 'r') as f:
        data = json.load(f)

    output_path = Path(args.output) if args.output else None
    fill_template(data, template_path=template_path, output_path=output_path)


if __name__ == "__main__":
    main()
