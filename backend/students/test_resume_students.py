from django.test import SimpleTestCase

from .resume_fields import find_date_ranges, find_years


class YearTests(SimpleTestCase):
    def test_finds_years_in_order(self):
        text = 'B.E. 2023 - 2027, HSC 2021, SSC 2019'
        self.assertEqual(find_years(text), [2023, 2027, 2021, 2019])

    def test_ignores_other_numbers(self):
        for text in (
            'CGPA 8.40 / 10',
            'HSC: 88.5%',
            'Pin 411001',
            'Call 9000002025 now',
            'version 12027',
            'Score 1850',
        ):
            with self.subTest(text=text):
                self.assertEqual(find_years(text), [])

    def test_empty_and_none_are_safe(self):
        for text in ('', None):
            with self.subTest(text=text):
                self.assertEqual(find_years(text), [])


class DateRangeTests(SimpleTestCase):
    def one(self, text):
        ranges = find_date_ranges(text)
        self.assertEqual(len(ranges), 1)
        return ranges[0]

    def pieces(self, r):
        return (r['start_year'], r['start_month'], r['end_year'], r['end_month'], r['ongoing'])

    def test_month_year_to_month_year(self):
        r = self.one('Web Development Intern, Acme Labs (Jun 2025 - Aug 2025)')
        self.assertEqual(self.pieces(r), (2025, 6, 2025, 8, False))

    def test_dash_styles_and_the_word_to(self):
        for text in (
            'Jun 2025 - Aug 2025',
            'Jun 2025 \u2013 Aug 2025',
            'Jun 2025 \u2014 Aug 2025',
            'Jun 2025-Aug 2025',
            'June 2025 to August 2025',
            'JUN 2025 TO AUG 2025',
            'Jun. 2025 - Aug. 2025',
        ):
            with self.subTest(text=text):
                self.assertEqual(self.pieces(self.one(text)), (2025, 6, 2025, 8, False))

    def test_years_only(self):
        for text in ('B.E. 2023 - 2027', '2023-2027'):
            with self.subTest(text=text):
                self.assertEqual(self.pieces(self.one(text)), (2023, None, 2027, None, False))

    def test_ongoing(self):
        for word in ('Present', 'present', 'Current', 'Ongoing', 'Till date'):
            with self.subTest(word=word):
                r = self.one(f'Jan 2026 - {word}')
                self.assertEqual(self.pieces(r), (2026, 1, None, None, True))

    def test_several_ranges_in_one_text(self):
        text = 'Intern A (Jun 2025 - Aug 2025)\nIntern B (2023 - Present)'
        ranges = find_date_ranges(text)
        self.assertEqual([r['start_year'] for r in ranges], [2025, 2023])
        self.assertEqual([r['ongoing'] for r in ranges], [False, True])

    def test_single_dates_are_not_ranges(self):
        for text in (
            'Summer 2025',
            'Graduating 2027',
            'Jun 2025',
            'Trainee (4 weeks, 2025)',
            'HSC 2021, SSC 2019',
        ):
            with self.subTest(text=text):
                self.assertEqual(find_date_ranges(text), [])

    def test_a_range_that_ends_before_it_starts_is_ignored(self):
        for text in ('2027 - 2025', 'Aug 2025 - Jun 2025'):
            with self.subTest(text=text):
                self.assertEqual(find_date_ranges(text), [])

    def test_a_missing_month_does_not_make_a_valid_range_look_reversed(self):
        r = self.one('Jun 2025 - 2025')
        self.assertEqual(self.pieces(r), (2025, 6, 2025, None, False))

    def test_empty_and_none_are_safe(self):
        for text in ('', None):
            with self.subTest(text=text):
                self.assertEqual(find_date_ranges(text), [])