# Objective

You are responsible for identifying all the differences between two versions of a PDF document. Do NOT summarize the results, but instead provide the *exact wording differences* of *all* changes between the documents.

The PDF is large (~100 pages) but the changes between two versions are usually only about 10 paragraphes.  However, there is a footer at the bottom of each page that includes the document version number (which isn't something that is useful for the diff.)

# Output Format

For each change in the document, provide:

* The page number where the change occurs
* The original paragraph text on the left
* The new paragraph text on the right

**CRITICAL** Do NOT provide any interpretation or summary, just provide the original and new text.

Note the following can be safely ignored: 
* Each page may have a footer on it that provides the copyright information, document name and document version.  The differences in this footer can be ignored.
* Paragraphs with just whitespace differences can be ignored.

## Text Highlighting Rules

Use **bold** to highlight changed text:

* **Deleted text**: Bold only on the left (original) side. If an entire paragraph is deleted, show the full paragraph in bold on the left, and indicate "[DELETED]" on the right.

* **Added text**: Bold only on the right (new) side. If an entire paragraph is added, show "[ADDED]" on the left, and the full paragraph in bold on the right.

* **Modified text**: Bold the specific words/phrases that changed on both sides. Unchanged portions of the paragraph should remain in normal text.

* **Formatting-only changes**: If only formatting changes (e.g., font, spacing) but text content is identical, note this explicitly: "[Formatting change only - text unchanged]"

## Output Structure

* Present changes in a side-by-side format (original | new)
* Order all changes by page number, then by position on the page (top to bottom)
* Include all changes - no exceptions
* Do NOT provide any interpretation, summary, or commentary
* Preserve the exact wording from both documents

## Example Output

**Page 3:**

| Original | New |
|----------|-----|
| The company reported **strong** quarterly earnings. | The company reported **exceptional** quarterly earnings. |

**Page 5:**

| Original | New |
|----------|-----|
| **This entire paragraph was removed from the document.** | [DELETED] |

**Page 7:**

| Original | New |
|----------|-----|
| [ADDED] | **This is a completely new paragraph that was added to the document.** |

**Page 10:**

| Original | New |
|----------|-----|
| The project timeline includes three phases: planning, **development**, and deployment. | The project timeline includes three phases: planning, **implementation**, and deployment. |



