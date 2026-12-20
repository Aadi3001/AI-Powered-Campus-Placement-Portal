from django.test import SimpleTestCase

from .resume_fields import find_marks


def shape(text):
    """(kind, value, scale) for each mark found, in order."""
    return [(m['kind'], m['value'], m['scale']) for m in find_marks(text)]


class MarksTests(SimpleTestCase):
    def test_percentages(self):
        self.assertEqual(
            shape('HSC: 88.5%, SSC: 91.2%'),
            [('percentage', 88.5, 100.0), ('percentage', 91.2, 100.0)],
        )
        self.assertEqual(shape('Scored 85 % in boards'), [('percentage', 85.0, 100.0)])

    def test_cgpa_with_a_written_scale(self):
        for text in ('CGPA: 8.40 / 10', 'CGPA 8.4/10', 'cgpa = 8.4 / 10', 'C.G.P.A: 8.4 / 10'):
            with self.subTest(text=text):
                self.assertEqual(shape(text), [('cgpa', 8.4, 10.0)])

    def test_cgpa_without_a_scale_keeps_the_scale_unknown(self):
        self.assertEqual(shape('Current CGPA: 8.0'), [('cgpa', 8.0, None)])
        self.assertEqual(shape('CGPA 9'), [('cgpa', 9.0, None)])

    def test_gpa_on_a_four_point_scale(self):
        self.assertEqual(shape('GPA: 3.8 / 4.0'), [('gpa', 3.8, 4.0)])

    def test_label_after_the_number(self):
        self.assertEqual(shape('8.7 CGPA'), [('cgpa', 8.7, None)])
        self.assertEqual(shape('3.2 GPA'), [('gpa', 3.2, None)])
        self.assertEqual(shape('8.7 / 10 CGPA'), [('cgpa', 8.7, 10.0)])

    def test_two_marks_on_one_line_come_out_in_order(self):
        # Taken from a real sample resume
        self.assertEqual(
            shape('3.2 GPA, IT GPA: 3.5'),
            [('gpa', 3.2, None), ('gpa', 3.5, None)],
        )

    def test_marks_inside_a_realistic_education_line(self):
        text = 'B.E. in Information Technology, Sample Institute, 2027 - CGPA 8.4'
        self.assertEqual(shape(text), [('cgpa', 8.4, None)])

    def test_each_mark_remembers_where_it_was_found(self):
        marks = find_marks('HSC: 88.5%, SSC: 91.2%')
        self.assertEqual(marks[0]['start'], 5)
        self.assertLess(marks[0]['start'], marks[1]['start'])

    def test_numbers_that_are_not_marks(self):
        for text in (
            'Languages: Python 2.7.3 | Java 7 | C, C++ | HTML',
            'Windows XP, 7, 8 and 10',
            'B.E. in IT, 2027',
            'Jun 2025 - Aug 2025',
            'Version 3.5 released',
        ):
            with self.subTest(text=text):
                self.assertEqual(find_marks(text), [])

    def test_impossible_values_are_dropped(self):
        for text in (
            'Improved speed by 340%',
            'Reached 0% error',
            'GPA 85',
            'CGPA 11',
            'CGPA 9.5 / 4',
            'CGPA 8.4 / 12',
        ):
            with self.subTest(text=text):
                self.assertEqual(find_marks(text), [])

    def test_it_cannot_tell_a_mark_from_other_percentages(self):
        # Known limit: this has the SHAPE of a mark. Callers must run
        # find_marks only on education lines.
        self.assertEqual(shape('Improved speed by 40%'), [('percentage', 40.0, 100.0)])

    def test_empty_and_none_are_safe(self):
        for text in ('', None):
            with self.subTest(text=text):
                self.assertEqual(find_marks(text), [])