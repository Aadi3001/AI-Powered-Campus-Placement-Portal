from django.test import SimpleTestCase

from .resume_fields import label_marks


def levels(text):
    """(level, kind, value) for each mark found, in order."""
    return [(m['level'], m['kind'], m['value']) for m in label_marks(text)]


class MarkLevelTests(SimpleTestCase):
    def test_school_marks_on_one_line(self):
        for text in ('HSC: 88.5%, SSC: 91.2%', 'HSC - 88.5%, SSC - 91.2%'):
            with self.subTest(text=text):
                self.assertEqual(levels(text), [
                    ('12th', 'percentage', 88.5),
                    ('10th', 'percentage', 91.2),
                ])

    def test_numbered_classes_with_the_board_name_in_brackets(self):
        text = '12th (HSC): 85%\n10th (SSC): 90%'
        self.assertEqual(levels(text), [
            ('12th', 'percentage', 85.0),
            ('10th', 'percentage', 90.0),
        ])

    def test_degree_then_school_marks(self):
        text = 'B.E. (Mechanical): CGPA 8.1\n12th (HSC): 85%\n10th (SSC): 90%'
        self.assertEqual(levels(text), [
            ("Bachelor's", 'cgpa', 8.1),
            ('12th', 'percentage', 85.0),
            ('10th', 'percentage', 90.0),
        ])

    def test_the_keyword_can_be_on_the_line_above(self):
        text = 'B.Tech Computer Science, Example University, 2026\nCGPA 7.9/10'
        self.assertEqual(levels(text), [("Bachelor's", 'cgpa', 7.9)])

    def test_a_realistic_degree_line(self):
        text = 'B.E. in Information Technology, Sample Institute, 2027 - CGPA 8.4'
        self.assertEqual(levels(text), [("Bachelor's", 'cgpa', 8.4)])

    def test_other_ways_to_write_a_degree(self):
        for text in ('BE Computer Engineering, CGPA 8.0', 'BTech IT - CGPA 8.0',
                     'Bachelor of Science: CGPA 8.0', 'B.Sc. Physics, 8.0 CGPA'):
            with self.subTest(text=text):
                self.assertEqual(levels(text)[0][0], "Bachelor's")

    def test_masters_and_diploma(self):
        self.assertEqual(levels('M.Tech in Data Science, CGPA 9.1'),
                         [("Master's", 'cgpa', 9.1)])
        self.assertEqual(levels('MBA - 7.8 CGPA'), [("Master's", 'cgpa', 7.8)])
        text = 'Diploma in IT (Polytechnic): 82%\nB.E. IT, CGPA 7.5'
        self.assertEqual(levels(text), [
            ('Diploma', 'percentage', 82.0),
            ("Bachelor's", 'cgpa', 7.5),
        ])

    def test_higher_secondary_is_not_mistaken_for_secondary(self):
        text = 'Higher Secondary School: 85%\nSecondary School: 90%'
        self.assertEqual(levels(text), [
            ('12th', 'percentage', 85.0),
            ('10th', 'percentage', 90.0),
        ])

    def test_a_mark_with_no_keyword_before_it_has_no_level(self):
        self.assertEqual(levels('3.2 GPA, IT GPA: 3.5'), [
            (None, 'gpa', 3.2),
            (None, 'gpa', 3.5),
        ])

    def test_ordinary_words_are_not_degrees(self):
        for text in ('I want to be a developer. CGPA: 8.0',
                     'Mechanism: 84%',
                     'Medical Sciences, 8.0 CGPA'):
            with self.subTest(text=text):
                self.assertIsNone(levels(text)[0][0])

    def test_the_mark_keeps_its_scale_and_position(self):
        mark = label_marks('B.E. CGPA 8.4 / 10')[0]
        self.assertEqual(mark['scale'], 10.0)
        self.assertEqual(mark['start'], 5)

    def test_empty_and_none_are_safe(self):
        for text in ('', None):
            with self.subTest(text=text):
                self.assertEqual(label_marks(text), [])


class DegreeWordingTests(SimpleTestCase):
    def test_degree_abbreviations_seen_in_real_resumes(self):
        for text, level in (
            ('BS in Computer Science, CGPA 3.4', "Bachelor's"),
            ('B . S. in Computer Science, GPA 3.4', "Bachelor's"),
            ('MS in Data Science, GPA 3.9', "Master's"),
            ('M . S. in Data Science, GPA 3.9', "Master's"),
        ):
            with self.subTest(text=text):
                self.assertEqual(levels(text)[0][0], level)

    def test_lowercase_ms_and_bs_and_letters_inside_words_are_not_degrees(self):
        for text in ('Latency under 40 ms, 84%', 'Handled jobs: 84%', 'Used tabs and bs notes, 84%'):
            with self.subTest(text=text):
                self.assertIsNone(levels(text)[0][0])


class StateCodeTests(SimpleTestCase):
    def test_us_state_codes_are_not_degrees(self):
        for text in ('University of Maine, Orono, ME - GPA 3.5',
                     'Mississippi State University, Starkville, MS - GPA 3.5'):
            with self.subTest(text=text):
                self.assertIsNone(levels(text)[0][0])

    def test_me_and_ms_at_the_start_of_a_line_are_still_degrees(self):
        for text, level in (('ME in Computer Science, CGPA 8.0', "Master's"),
                            ('MS in Data Science, GPA 3.9', "Master's")):
            with self.subTest(text=text):
                self.assertEqual(levels(text)[0][0], level)