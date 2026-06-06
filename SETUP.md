# Setup

## Prerequisites

1. **Claude Code** installed and authenticated.

2. **Python 3.8+** with packages:
   ```bash
   pip install python-docx lxml
   ```

3. **Pandoc** (for .docx to markdown conversion):
   ```bash
   # macOS
   brew install pandoc

   # Linux
   sudo apt-get install pandoc

   # Windows
   choco install pandoc
   ```

## Installation

### Option A: Local plugin (recommended for trying it out)

```bash
git clone https://github.com/dcchaun/executive-briefing-reviewer.git
```

Then in Claude Code:
```
/plugin install --dir ~/executive-briefing-reviewer
```

### Option B: Direct from GitHub

```
/plugin install dcchaun/executive-briefing-reviewer
```

## Template Setup

This plugin ships without a .docx template because every organization's format is different. To set up yours:

1. Place your template .docx in `templates/`
2. If using `generate-briefing`, update `TEMPLATE_PATH` in `scripts/template_writer.py` to match your filename
3. Run `python3 scripts/template_writer.py --inspect` to see the table structure the script will map content into

## Directory Setup

Create a working directory for your briefing docs:

```bash
mkdir -p ~/Documents/briefing-docs/2026/{January,February,March,April,May,June,July,August,September,October,November,December}
```

Place .docx files in the appropriate month folder. The review skill searches recursively.

## Verify Installation

Open Claude Code in your briefing docs directory and run:
```
/executive-briefing-reviewer:review --help
```

## Customization

See the README for guidance on adapting the checklist, strategic guide, and skills to your organization's template and review criteria.
