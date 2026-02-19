#!/usr/bin/env python3
"""Compare two PDF files and output a markdown diff."""

import re
import sys
import difflib
import pdfplumber
from itertools import groupby

BULLET_RE = re.compile(r'[•●◆▶‣⁃]')

HEADER_THRESHOLD = 0.09  # words at y < 9% of page height are the repeating page header
FOOTER_THRESHOLD = 0.96  # words at y > 96% of page height are footer
LINE_GAP_THRESHOLD = 5   # points: words within this y-distance are on the same line
PARA_GAP_POINTS = 8      # points: gap between line bottom and next line top triggers new paragraph
SIMILARITY_THRESHOLD = 0.3  # min word-level ratio to treat a replace as a modify vs separate delete+insert


def extract_items(pdf_path):
    """Return flat list of (page_num, paragraph_text) with footers filtered out."""
    items = []
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages, 1):
            h = page.height
            words = page.extract_words(keep_blank_chars=False)
            words = [w for w in words if HEADER_THRESHOLD < w['top'] / h < FOOTER_THRESHOLD]
            for para in group_into_paragraphs(words):
                items.append((page_num, para))
    return items


def group_into_paragraphs(words):
    """Group word dicts into paragraph strings based on position."""
    if not words:
        return []

    words = sorted(words, key=lambda w: (round(w['top']), w['x0']))

    # Group into lines by y-proximity, anchored to first word of each line
    lines = []
    current_line = [words[0]]
    for word in words[1:]:
        if abs(word['top'] - current_line[0]['top']) <= LINE_GAP_THRESHOLD:
            current_line.append(word)
        else:
            lines.append(sorted(current_line, key=lambda w: w['x0']))
            current_line = [word]
    lines.append(sorted(current_line, key=lambda w: w['x0']))

    # Group lines into paragraphs by gap between line bottom and next line top
    paragraphs = []
    current_para = [lines[0]]
    for i in range(1, len(lines)):
        prev_bottom = max(w['bottom'] for w in lines[i - 1])
        curr_top = min(w['top'] for w in lines[i])
        gap = curr_top - prev_bottom
        if gap > PARA_GAP_POINTS:
            text = lines_to_text(current_para)
            if text.strip():
                paragraphs.append(text)
            current_para = [lines[i]]
        else:
            current_para.append(lines[i])

    text = lines_to_text(current_para)
    if text.strip():
        paragraphs.append(text)

    return paragraphs


def lines_to_text(lines):
    """Join lines of words into a single string, de-hyphenating line breaks."""
    parts = [' '.join(w['text'] for w in line) for line in lines]
    result = ''
    for i, part in enumerate(parts):
        if i == 0:
            result = part
        elif result.endswith('-'):
            result = result[:-1] + part  # strip hyphen and join without space
        else:
            result += ' ' + part
    return BULLET_RE.sub('•', result)


def word_diff(old_text, new_text):
    """Return (old_marked, new_marked) with ** around changed words."""
    old_words = old_text.split()
    new_words = new_text.split()
    matcher = difflib.SequenceMatcher(None, old_words, new_words, autojunk=False)

    old_parts = []
    new_parts = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        old_chunk = ' '.join(old_words[i1:i2])
        new_chunk = ' '.join(new_words[j1:j2])
        if tag == 'equal':
            if old_chunk:
                old_parts.append(old_chunk)
            if new_chunk:
                new_parts.append(new_chunk)
        elif tag == 'delete':
            if old_chunk:
                old_parts.append(f'**{old_chunk}**')
        elif tag == 'insert':
            if new_chunk:
                new_parts.append(f'**{new_chunk}**')
        elif tag == 'replace':
            if old_chunk:
                old_parts.append(f'**{old_chunk}**')
            if new_chunk:
                new_parts.append(f'**{new_chunk}**')

    return ' '.join(old_parts), ' '.join(new_parts)


def escape_pipe(text):
    return text.replace('|', '\\|')


def compare(old_items, new_items):
    """Global diff across all pages. Returns list of (page_num, old_text_or_None, new_text_or_None)."""
    old_texts = [text for _, text in old_items]
    new_texts = [text for _, text in new_items]
    matcher = difflib.SequenceMatcher(None, old_texts, new_texts, autojunk=False)

    changes = []  # (page_num, old_text|None, new_text|None)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == 'equal':
            continue
        elif tag == 'delete':
            for page_num, para in old_items[i1:i2]:
                changes.append((page_num, para, None))
        elif tag == 'insert':
            for page_num, para in new_items[j1:j2]:
                changes.append((page_num, None, para))
        elif tag == 'replace':
            old_chunk = old_items[i1:i2]
            new_chunk = new_items[j1:j2]
            for (old_pg, old_p), (new_pg, new_p) in zip(old_chunk, new_chunk):
                ratio = difflib.SequenceMatcher(None, old_p.split(), new_p.split(), autojunk=False).ratio()
                if ratio >= SIMILARITY_THRESHOLD:
                    changes.append((old_pg, old_p, new_p))
                else:
                    changes.append((old_pg, old_p, None))
                    changes.append((new_pg, None, new_p))
            for pg, para in old_chunk[len(new_chunk):]:
                changes.append((pg, para, None))
            for pg, para in new_chunk[len(old_chunk):]:
                changes.append((pg, None, para))

    return remove_moves(changes)


def remove_moves(changes):
    """Drop (deleted, None) / (None, added) pairs where the text is identical — pure page shifts."""
    deleted = {}  # text -> [index]
    added = {}    # text -> [index]
    for i, (_, old_text, new_text) in enumerate(changes):
        if old_text is not None and new_text is None:
            deleted.setdefault(old_text, []).append(i)
        elif old_text is None and new_text is not None:
            added.setdefault(new_text, []).append(i)

    to_remove = set()
    for text, del_indices in deleted.items():
        if text in added:
            n = min(len(del_indices), len(added[text]))
            for k in range(n):
                to_remove.add(del_indices[k])
                to_remove.add(added[text][k])

    return [c for i, c in enumerate(changes) if i not in to_remove]


def format_change(old_text, new_text):
    """Return (old_cell, new_cell) formatted for a markdown table row."""
    if old_text is None:
        return '[ADDED]', f'**{escape_pipe(new_text)}**'
    if new_text is None:
        return f'**{escape_pipe(old_text)}**', '[DELETED]'
    old_marked, new_marked = word_diff(old_text, new_text)
    return escape_pipe(old_marked), escape_pipe(new_marked)


def main():
    if len(sys.argv) != 3:
        print('Usage: compare.py <old.pdf> <new.pdf>', file=sys.stderr)
        sys.exit(1)

    old_path, new_path = sys.argv[1], sys.argv[2]

    print('Extracting text...', file=sys.stderr)
    old_items = extract_items(old_path)
    new_items = extract_items(new_path)

    print('Comparing...', file=sys.stderr)
    changes = compare(old_items, new_items)

    if not changes:
        print('No differences found.')
        return

    for page_num, group in groupby(changes, key=lambda c: c[0]):
        print(f'**Page {page_num}:**\n')
        print('| Original | New |')
        print('|----------|-----|')
        for _, old_text, new_text in group:
            old_cell, new_cell = format_change(old_text, new_text)
            print(f'| {old_cell} | {new_cell} |')
        print()


if __name__ == '__main__':
    main()
