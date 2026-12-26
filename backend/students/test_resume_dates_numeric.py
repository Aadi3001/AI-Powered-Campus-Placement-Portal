from django.test import SimpleTestCase

from .resume_fields import find_date_ranges


def pieces(r):
    return (r['start_year'], r['start_month'], r['end_year'], r['end_month'], r['ongoing'])


class NumericMonthTests(SimpleTestCase):
    def one(self, text):
        ranges = find_date_ranges(text)
        self.assertEqual(len(ranges), 1)
        return pieces(ranges[0])

    def test_month_slash_year_ranges(self):
        for text, expected in (
            ('03/2023 - Present', (2023, 3, None, None, True)),
            ('04/2022 to Present', (2022, 4, None, None, True)),
            ('06/2020 to 12/2022', (2020, 6, 2022, 12, False)),
            ('1/2019 - 11/2020', (2019, 1, 2020, 11, False)),
            ('\u2013 06/2020 \u2013 12/2022 \u2013', (2020, 6, 2022, 12, False)),
        ):
            with self.subTest(text=text):
                self.assertEqual(self.one(text), expected)

    def test_a_noisy_line_from_a_real_resume(self):
        self.assertEqual(self.one('El 03/2023 - Present \u00a9 New York, NY'), (2023, 3, None, None, True))

    def test_a_range_wrapped_over_two_lines(self):
        self.assertEqual(self.one('04/2022 to\nPresent'), (2022, 4, None, None, True))
        self.assertEqual(self.one('Jan 2022 -\nPresent'), (2022, 1, None, None, True))

    def test_mixed_styles(self):
        self.assertEqual(self.one('Jun 2025 - 08/2025'), (2025, 6, 2025, 8, False))

    def test_invalid_months_are_not_taken_for_months(self):
        # 13 and 00 are not months, so the year is read without one
        self.assertEqual(self.one('13/2020 - 2022'), (2020, None, 2022, None, False))
        self.assertEqual(self.one('00/2020 - 2022'), (2020, None, 2022, None, False))

    def test_a_reversed_numeric_range_is_ignored(self):
        self.assertEqual(find_date_ranges('12/2022 - 06/2020'), [])

    def test_slashes_elsewhere_are_not_dates(self):
        for text in ('Marks 8/10 in 2023', 'Date 05/2015', 'On call 24/7 since 2023'):
            with self.subTest(text=text):
                self.assertEqual(find_date_ranges(text), [])


class SpacedToTests(SimpleTestCase):
    def test_a_stray_space_inside_the_word_to(self):
        # Seen in a real resume: "06/2018 t o" then "03/2022" on the next line
        for text in ('06/2018 t o\n03/2022', '06/2018 t o 03/2022', 'Jun 2018 t o Aug 2019'):
            with self.subTest(text=text):
                ranges = find_date_ranges(text)
                self.assertEqual(len(ranges), 1)

    def test_the_spaced_word_still_needs_dates_around_it(self):
        for text in ('2018 t o do', 'went t o 2019', 'Jun 2018 t o'):
            with self.subTest(text=text):
                self.assertEqual(find_date_ranges(text), [])


class SpacedSlashTests(SimpleTestCase):
    def one(self, text):
        ranges = find_date_ranges(text)
        self.assertEqual(len(ranges), 1)
        return pieces(ranges[0])

    def test_spaces_around_the_slash_in_a_numeric_month(self):
        for text, expected in (
            ('06/2016 to 12 /2018', (2016, 6, 2018, 12, False)),
            ('06 / 2016 - 12 / 2018', (2016, 6, 2018, 12, False)),
            ('03 /2022 to Present', (2022, 3, None, None, True)),
            ('06/2016 to\n12 /2018', (2016, 6, 2018, 12, False)),
        ):
            with self.subTest(text=text):
                self.assertEqual(self.one(text), expected)

    def test_marks_written_with_a_slash_are_still_not_dates(self):
        for text in ('Marks 8 / 10 in 2023', 'Rated 9 / 10 on 2023 reviews'):
            with self.subTest(text=text):
                self.assertEqual(find_date_ranges(text), [])