from django.test import SimpleTestCase

from .resume_parser import parse_certifications


def cert(title, issuer='', year=None):
    return {'title': title, 'issuing_organization': issuer, 'year': year}


class ParseCertificationsTests(SimpleTestCase):
    def test_title_issuer_and_year_in_the_usual_layouts(self):
        lines = [
            'Python for Everybody - Example Online Academy (2025)',
            'Cloud Fundamentals (Example Cloud, 2025)',
            'IoT Basics - Sample Learning Hub (2025)',
            'Data Basics (Example Academy)',
        ]
        self.assertEqual(parse_certifications(lines), [
            cert('Python for Everybody', 'Example Online Academy', 2025),
            cert('Cloud Fundamentals', 'Example Cloud', 2025),
            cert('IoT Basics', 'Sample Learning Hub', 2025),
            cert('Data Basics', 'Example Academy'),
        ])

    def test_the_issuer_can_be_the_first_word_of_the_title(self):
        lines = [
            'AWS Certified Solutions Architect - Associate (2025)',
            'Meta Front- End Developer Prof essional Certif icate (2023)',
            '\u2022 Oracle Certified Professional: Java SE ll Developer (2023)',
            'Google Cloud Professional Cloud Developer (2022)',
        ]
        self.assertEqual(parse_certifications(lines), [
            cert('AWS Certified Solutions Architect - Associate', 'AWS', 2025),
            cert('Meta Front- End Developer Prof essional Certif icate', 'Meta', 2023),
            cert('Oracle Certified Professional: Java SE ll Developer', 'Oracle', 2023),
            cert('Google Cloud Professional Cloud Developer', 'Google', 2022),
        ])

    def test_a_title_wrapped_over_two_lines_becomes_one_entry(self):
        lines = ['AWS Certified Sol utions Architect -', 'Professional (SAP- CO2)']
        self.assertEqual(parse_certifications(lines), [
            cert('AWS Certified Sol utions Architect - Professional (SAP- CO2)', 'AWS'),
        ])

    def test_an_exam_code_in_brackets_is_not_an_issuer(self):
        lines = ['Certified Kubernetes Administrator (CKA)']
        self.assertEqual(parse_certifications(lines), [
            cert('Certified Kubernetes Administrator (CKA)'),
        ])

    def test_bare_titles_have_no_issuer_unless_the_first_word_names_one(self):
        lines = ['Platform Developer II', 'Platform Developer I',
                 'Salesforce Administrator', 'Platform App Builder']
        self.assertEqual(parse_certifications(lines), [
            cert('Platform Developer II'),
            cert('Platform Developer I'),
            cert('Salesforce Administrator', 'Salesforce'),
            cert('Platform App Builder'),
        ])

    def test_a_year_at_the_end_without_brackets(self):
        self.assertEqual(parse_certifications(['Docker Essentials, 2023']), [
            cert('Docker Essentials', '', 2023),
        ])

    def test_descriptions_and_leftovers_are_skipped(self):
        # Lines from a real resume where other text was absorbed into this section
        lines = [
            'AWS Solutions Architect',
            'Professional-level certification focused on',
            'complex cloud design and deployment.',
            'Certified FinTech Expert',
            'Focus on digital payments, blockchain',
            'fundamentals, and financial regulations.',
            'LANGUAGES', 'English', 'Native', 'German', 'Advanced',
            '-----', '-----', '\u2022 months .',
            '\u2022 Authored 100+ unit and integration tests using Jest and Cypress, achieving',
            '92% code coverage across the primary API services.',
        ]
        self.assertEqual(parse_certifications(lines), [
            cert('AWS Solutions Architect', 'AWS'),
            cert('Certified FinTech Expert'),
        ])

    def test_dates_on_their_own_are_not_certificates(self):
        self.assertEqual(parse_certifications(['Jan 2023', 'May 2021 - Present', '2019 - 2021']), [])

    def test_empty_input(self):
        for lines in ([], [''], ['   '], None):
            with self.subTest(lines=lines):
                self.assertEqual(parse_certifications(lines), [])