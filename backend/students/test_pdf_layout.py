from django.test import SimpleTestCase

from .pdf_layout import is_label_column_layout, order_pages


def block(x0, y0, text, width=None):
    """A PyMuPDF-style text block: (x0, y0, x1, y1, text, block_no, block_type)."""
    x1 = x0 + (width if width is not None else 6 * len(text))
    return (x0, y0, x1, y0 + 12, text + '\n', 0, 0)


def texts(page):
    return [b[4].strip() for b in page]


# Stored the way the real files store them: the whole left column first.
LABEL_PAGE = [
    block(255, 53, 'JANE TESTER'),
    block(34, 153, 'OBJECTIVE'),
    block(34, 288, 'EDUCATION'),
    block(35, 313, '05/2015'),
    block(34, 363, 'SKILLS'),
    block(141, 179, 'Developer with eight years of experience in APIs and cloud systems.'),
    block(141, 314, 'B.S. in Computer Science'),
    block(141, 389, 'Languages: Python, Go'),
]

# A normal single column, with a right-aligned date, deliberately NOT sorted by height
NORMAL_PAGE = [
    block(242, 29, 'JOHN DOE'),
    block(38, 104, 'OBJECTIVE'),
    block(38, 132, 'Engineer with eight years of experience in mobile and web development.'),
    block(38, 204, 'EXPERIENCE'),
    block(454, 231, 'Jan 2022 - Present'),
    block(37, 231, 'APEX NEOTRUST I CHICAGO, IL'),
    block(40, 263, '- Architected a unified cross-platform mobile wallet used by many people'),
    block(38, 677, 'EDUCATION'),
    block(455, 701, 'Graduated Jun 2018'),
    block(38, 701, 'NORTHWESTERN UNIVERSITY I EVANSTON, IL'),
]

# Headings in two columns (a sidebar plus a main column), most text in the right one
SIDEBAR_PAGE = [
    block(40, 120, 'SKILLS'),
    block(40, 140, 'Python'),
    block(40, 200, 'CERTIFICATES'),
    block(215, 120, 'EDUCATION'),
    block(215, 140, 'B.E. Computer Engineering, Sample Institute, 2027 and a long line of text'),
    block(215, 200, 'EXPERIENCE'),
    block(215, 220, 'Data Intern at Gamma Analytics, cleaned datasets and built dashboards'),
]


class DetectionTests(SimpleTestCase):
    def test_a_left_label_column_is_detected(self):
        self.assertTrue(is_label_column_layout(LABEL_PAGE))

    def test_a_normal_single_column_is_not(self):
        self.assertFalse(is_label_column_layout(NORMAL_PAGE))

    def test_headings_in_two_columns_are_not(self):
        self.assertFalse(is_label_column_layout(SIDEBAR_PAGE))

    def test_fewer_than_two_headings_is_not(self):
        page = [block(34, 288, 'EDUCATION'), block(141, 314, 'B.S. in Computer Science')]
        self.assertFalse(is_label_column_layout(page))

    def test_empty_input_is_not(self):
        self.assertFalse(is_label_column_layout([]))
        self.assertFalse(is_label_column_layout([block(34, 10, 'EDUCATION'), block(34, 20, 'SKILLS')]))


class OrderingTests(SimpleTestCase):
    def test_a_label_column_page_is_read_top_to_bottom(self):
        ordered = order_pages([LABEL_PAGE])
        self.assertEqual(texts(ordered[0]), [
            'JANE TESTER',
            'OBJECTIVE',
            'Developer with eight years of experience in APIs and cloud systems.',
            'EDUCATION',
            '05/2015',
            'B.S. in Computer Science',
            'SKILLS',
            'Languages: Python, Go',
        ])

    def test_other_layouts_keep_their_stored_order(self):
        for page in (NORMAL_PAGE, SIDEBAR_PAGE):
            with self.subTest(first=texts(page)[0]):
                self.assertEqual(order_pages([page]), [page])

    def test_every_page_is_sorted_when_the_document_is_a_label_column_layout(self):
        # Page 2 has no headings of its own; its date is stored before the text beside it
        page_two = [
            block(141, 100, 'Second job description line that continues from the first page'),
            block(35, 99, '2019'),
        ]
        ordered = order_pages([LABEL_PAGE, page_two])
        self.assertEqual(texts(ordered[1]), [
            '2019',
            'Second job description line that continues from the first page',
        ])

    def test_empty_document(self):
        self.assertEqual(order_pages([]), [])
        self.assertEqual(order_pages([[]]), [[]])