import tempfile
from pathlib import Path

import pymupdf
from django.test import SimpleTestCase

from .resume_sections import split_into_sections
from .utils import extract_text_from_pdf


def make_pdf(path, items):
    """items: (x, y, text, size). Each item is drawn in the order given."""
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)
    for x, y, text, size in items:
        page.insert_text((x, y), text, fontsize=size)
    doc.save(str(path))
    doc.close()


def sections_of(items):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / 'resume.pdf'
        make_pdf(path, items)
        return {s.key: s.lines for s in split_into_sections(extract_text_from_pdf(path))}


class ExtractLayoutTests(SimpleTestCase):
    def test_a_left_label_column_resume_is_split_correctly(self):
        # Drawn the way the real files store them: the whole left column first
        sections = sections_of([
            (255, 53, 'JANE TESTER', 14), (100, 113, 'jane@example.com', 10),
            (34, 153, 'OBJECTIVE', 11), (34, 288, 'EDUCATION', 11), (35, 313, '05/2015', 10),
            (34, 363, 'SKILLS', 11), (34, 501, 'EXPERIENCE', 11),
            (35, 525, '04/2022 to Present', 10),
            (141, 179, 'Developer with experience in APIs.', 10),
            (141, 314, 'B.S. in Computer Science', 10),
            (141, 389, 'Languages: Python, Go', 10), (141, 404, 'Frontend: React, Next.js', 10),
            (141, 526, 'Lead Engineer', 10),
            (144, 561, '- Built a ledger system', 10), (144, 580, '- Migrated a dashboard', 10),
        ])
        self.assertEqual(list(sections), ['header', 'summary', 'education', 'skills', 'experience'])
        self.assertEqual(sections['education'], ['05/2015', 'B.S. in Computer Science'])
        self.assertEqual(sections['skills'], ['Languages: Python, Go', 'Frontend: React, Next.js'])
        self.assertEqual(sections['experience'], [
            '04/2022 to Present', 'Lead Engineer',
            '- Built a ledger system', '- Migrated a dashboard',
        ])

    def test_a_normal_single_column_resume_is_read_as_before(self):
        sections = sections_of([
            (242, 29, 'JOHN DOE', 14),
            (38, 104, 'OBJECTIVE', 11), (38, 132, 'Engineer with eight years.', 10),
            (38, 204, 'EXPERIENCE', 11), (37, 231, 'APEX I CHICAGO', 10),
            (454, 232, 'Jan 2022 - Present', 10), (40, 263, '- Built things', 10),
            (38, 677, 'EDUCATION', 11), (38, 701, 'NORTHWESTERN UNIVERSITY', 10),
        ])
        self.assertEqual(list(sections), ['header', 'summary', 'experience', 'education'])
        self.assertEqual(sections['education'], ['NORTHWESTERN UNIVERSITY'])