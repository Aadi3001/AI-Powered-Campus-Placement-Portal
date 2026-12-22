from django.test import SimpleTestCase

from .resume_parser import parse_education


def mark(kind, value, scale):
    return {'kind': kind, 'value': value, 'scale': scale}


def entry(level, institution, year, mark=None):
    return {'level': level, 'institution': institution,
            'year_of_completion': year, 'mark': mark}


class ParseEducationTests(SimpleTestCase):
    def test_degree_line_with_school_marks_below_it(self):
        lines = [
            'B.E. in Information Technology, Sample Institute of Technology, 2027',
            'CGPA: 8.40 / 10',
            'HSC: 88.5%, SSC: 91.2%',
        ]
        self.assertEqual(parse_education(lines), [
            entry("Bachelor's", 'Sample Institute of Technology', 2027, mark('cgpa', 8.4, 10.0)),
            entry('12th', '', None, mark('percentage', 88.5, 100.0)),
            entry('10th', '', None, mark('percentage', 91.2, 100.0)),
        ])

    def test_cgpa_on_the_line_after_the_degree(self):
        lines = ['B.Tech Computer Science, Example University, 2026', 'CGPA 7.9/10']
        self.assertEqual(parse_education(lines), [
            entry("Bachelor's", 'Example University', 2026, mark('cgpa', 7.9, 10.0)),
        ])

    def test_no_institution_line_at_all(self):
        lines = ['B.E. (Mechanical): CGPA 8.1', '12th (HSC): 85%', '10th (SSC): 90%']
        self.assertEqual(parse_education(lines), [
            entry("Bachelor's", '', None, mark('cgpa', 8.1, None)),
            entry('12th', '', None, mark('percentage', 85.0, 100.0)),
            entry('10th', '', None, mark('percentage', 90.0, 100.0)),
        ])

    def test_institution_first_layout_from_a_real_template(self):
        lines = [
            'Southwestern University',
            'Georgetown, TX',
            'Bachelor of Arts in Computer Science, Minor in Business',
            'Aug. 2018 \u2013 May 2021',
            'Blinn College',
            'Bryan, TX',
            'Associate\u2019s in Liberal Arts',
            'Aug. 2014 \u2013 May 2018',
        ]
        self.assertEqual(parse_education(lines), [
            entry("Bachelor's", 'Southwestern University', 2021),
            # "Associate's" is not a level we know, so the level stays empty
            entry(None, 'Blinn College', 2018),
        ])

    def test_date_and_degree_before_the_institution(self):
        lines = ['05/2015', 'B.S. in Computer Science', 'New York University - New York, NY']
        self.assertEqual(parse_education(lines), [
            entry("Bachelor's", 'New York University', 2015),
        ])

    def test_two_degrees_written_degree_first(self):
        lines = [
            'B.S. in Computer Science', 'Example University',
            'M.S. in Artificial Intelligence', 'Demo Institute',
        ]
        self.assertEqual(parse_education(lines), [
            entry("Bachelor's", 'Example University', None),
            entry("Master's", 'Demo Institute', None),
        ])

    def test_school_names_are_not_taken_for_institutions(self):
        lines = ['Higher Secondary School: 85%', 'Secondary School: 90%']
        self.assertEqual(parse_education(lines), [
            entry('12th', '', None, mark('percentage', 85.0, 100.0)),
            entry('10th', '', None, mark('percentage', 90.0, 100.0)),
        ])

    def test_completion_year_comes_from_the_end_of_a_range(self):
        for text, year in (
            ('B.E. IT, Demo College, 2023 - 2027', 2027),
            ('B.E. IT, Demo College, Aug 2023 - May 2027', 2027),
            ('B.E. IT, Demo College, 2023 - Present', None),
        ):
            with self.subTest(text=text):
                self.assertEqual(parse_education([text]), [
                    entry("Bachelor's", 'Demo College', year),
                ])

    def test_a_mark_with_no_stated_scale_keeps_the_scale_empty(self):
        entries = parse_education(['B.S. in IT, Demo College', '3.2 GPA'])
        self.assertEqual(entries[0]['mark'], mark('gpa', 3.2, None))

    def test_nothing_is_invented_from_unrelated_text(self):
        self.assertEqual(parse_education(['Some unrelated text', 'Another line']), [])

    def test_empty_input(self):
        for lines in ([], [''], ['   '], None):
            with self.subTest(lines=lines):
                self.assertEqual(parse_education(lines), [])

    def test_a_stray_capital_I_or_J_between_words_is_a_separator(self):
        # Seen in five real sample resumes: a drawn bar comes out of the PDF as "I" or "J"
        for line, institution in (
            ('NORTHWESTERN UNIVERSITY I EVANSTON, IL', 'NORTHWESTERN UNIVERSITY'),
            ('COLUMBIA UNIVERSITY I NEW YORK, NY', 'COLUMBIA UNIVERSITY'),
            ('UNIVERSITY OF TEXAS AT AUSTIN J Austin, TX', 'UNIVERSITY OF TEXAS AT AUSTIN'),
            ('B.S. in Computer Science I Stanford University', 'Stanford University'),
        ):
            with self.subTest(line=line):
                self.assertEqual(parse_education([line])[0]['institution'], institution)

    def test_the_degree_and_year_survive_that_separator(self):
        lines = ['B.S. in Computer Science I Stanford University', '2011 - 2015']
        self.assertEqual(parse_education(lines), [
            entry("Bachelor's", 'Stanford University', 2015),
        ])

    def test_names_that_merely_contain_those_letters_stay_whole(self):
        for line, institution in (
            ('Indian Institute of Technology, Bombay', 'Indian Institute of Technology'),
            ('Jain University, Bangalore', 'Jain University'),
        ):
            with self.subTest(line=line):
                self.assertEqual(parse_education([line])[0]['institution'], institution)


class RealFileShapesTests(SimpleTestCase):
    def test_spaced_degree_and_a_dash_at_the_end_of_the_line(self):
        lines = ['05/2015', 'B . S. in Computer Science', 'New York University -', 'New York, NY']
        self.assertEqual(parse_education(lines), [entry("Bachelor's", 'New York University', 2015)])

    def test_bs_without_dots_after_the_institution_line(self):
        lines = ['University of Texas', 'Austin, TX', 'BS in Computer Science', '2013 - 2017']
        self.assertEqual(parse_education(lines), [entry("Bachelor's", 'University of Texas', 2017)])

    def test_bs_without_dots_before_the_institution_line(self):
        lines = [
            'BS in Computer Science in Real-Time Interactive Simulation',
            'DigiPen Institute of Technology, Redmond, WA',
            'Sep 2013 - May 2017',
        ]
        self.assertEqual(parse_education(lines), [
            entry("Bachelor's", 'DigiPen Institute of Technology', 2017),
        ])