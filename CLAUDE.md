# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Purpose

This is a PDF document comparison tool. Given two versions of a PDF (~100 pages), it identifies all textual differences and outputs them in a structured markdown format. The focus is on exact wording—no summarization or interpretation.

## Output Format Requirements

Changes are presented as a markdown table per page, ordered by page number then position (top to bottom):

```
**Page N:**

| Original | New |
|----------|-----|
| text with **changed words** bold | text with **changed words** bold |
```

### Text Highlighting Rules

- **Modified text**: Bold the specific changed words/phrases on both sides; unchanged text stays normal
- **Deleted paragraph**: Full paragraph bold on left, `[DELETED]` on right
- **Added paragraph**: `[ADDED]` on left, full paragraph bold on right
- **Formatting-only change**: Use `[Formatting change only - text unchanged]`

### What to Ignore

- Page footers (copyright, document name, version number)
- Whitespace-only differences

## Setup and Usage

```bash
# Create virtualenv and install dependencies (one-time)
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# Run a comparison
.venv/bin/python compare.py old.pdf new.pdf

# Save output to a file
.venv/bin/python compare.py old.pdf new.pdf > diff.md
```

## Key Constraints

- Output ALL changes—no exceptions, no summaries
- Preserve exact wording from both documents
- The documents are large (~100 pages) but typically have only ~10 changed paragraphs
