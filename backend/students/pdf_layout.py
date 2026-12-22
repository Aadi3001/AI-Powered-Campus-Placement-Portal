"""
Reading order for resumes whose headings sit in a narrow left column.

Some resume templates put the section labels (and dates) in a left column and
the real text in a wider right column. The PDF stores the whole left column
first, so plain extraction returns every heading in a row and only then the
text. For those files, and only those, the text blocks are put in order from
top to bottom, then left to right.

The thresholds below were chosen after looking at 18 sample resumes (all five
affected files came from one template family). They have not been tested on
other layouts.
"""
from .resume_sections import HEADING_TO_KEY, normalise

# Headings count as "stacked in one column" if their left edges are within this many points
MAX_HEADING_SPREAD = 5
# Body text counts as "in the right-hand column" if it starts this far right of the headings
MIN_COLUMN_OFFSET = 50
# At least this share of the body CHARACTERS must be in the right-hand column
MIN_OFFSET_SHARE = 0.5

# A PyMuPDF text block is (x0, y0, x1, y1, text, block_no, block_type)
X0, Y0, TEXT = 0, 1, 4


def _is_heading(block):
    return normalise(' '.join(block[TEXT].split())) in HEADING_TO_KEY


def is_label_column_layout(blocks):
    """True if the headings are stacked in a left column and the text sits to their right."""
    headings = [b for b in blocks if _is_heading(b)]
    bodies = [b for b in blocks if not _is_heading(b)]
    if len(headings) < 2 or not bodies:
        return False

    lefts = [b[X0] for b in headings]
    if max(lefts) - min(lefts) > MAX_HEADING_SPREAD:
        return False

    total = sum(len(b[TEXT].strip()) for b in bodies)
    if total == 0:
        return False
    to_the_right = sum(
        len(b[TEXT].strip()) for b in bodies if b[X0] > min(lefts) + MIN_COLUMN_OFFSET
    )
    return to_the_right / total >= MIN_OFFSET_SHARE


def order_pages(pages):
    """
    pages: a list of pages, each a list of text blocks in stored order.
    Returns the same structure. Pages are re-sorted (top to bottom, then left to
    right) only if the whole document has the left-label-column layout.
    """
    everything = [block for page in pages for block in page]
    if not is_label_column_layout(everything):
        return pages
    return [sorted(page, key=lambda b: (b[Y0], b[X0])) for page in pages]