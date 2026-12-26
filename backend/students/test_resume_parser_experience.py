from django.test import SimpleTestCase

from .resume_parser import split_experience_entries


def date(sy, sm, ey, em, ongoing):
    return {'start_year': sy, 'start_month': sm, 'end_year': ey,
            'end_month': em, 'ongoing': ongoing}


class SplitExperienceEntriesTests(SimpleTestCase):
    def test_role_dates_company_location_then_bullets(self):
        lines = [
            'Undergraduate Research Assistant', 'June 2020 \u2013 Present',
            'Texas A&M University', 'College Station, TX',
            '\u2022 Developed a REST API using FastAPI and PostgreSQL to store data from',
            'long-running experiments.',
            '\u2022 Explored ways to visualize GitHub collaboration in a classroom setting',
            'Information Technology Support Specialist', 'Sep. 2018 \u2013 Present',
            'Southwestern University', 'Georgetown, TX',
            '\u2022 Communicate with managers to set up campus computers',
        ]
        self.assertEqual(split_experience_entries(lines), [
            {'header': ['Undergraduate Research Assistant', 'Texas A&M University',
                        'College Station, TX'],
             'date': date(2020, 6, None, None, True),
             'description': [
                 'Developed a REST API using FastAPI and PostgreSQL to store data from long-running experiments.',
                 'Explored ways to visualize GitHub collaboration in a classroom setting']},
            {'header': ['Information Technology Support Specialist', 'Southwestern University',
                        'Georgetown, TX'],
             'date': date(2018, 9, None, None, True),
             'description': ['Communicate with managers to set up campus computers']},
        ])

    def test_date_first_with_a_wrapped_date_and_a_company_dash(self):
        lines = [
            '04/2022 to', 'Present', 'Lead Full-Stack Engineer', 'QuantCapital -', 'New York, NY',
            '\u2022 Engineered a real- time ledger system handling 50,000+ transactions per',
            'second using Node.js, reducing database write-lock contention by',
            '35% .',
            '06/2018 t o', '03/2022', 'Senior Software Developer', 'FinFlow Solutions -',
            'Jersey City, NJ', '\u2022 Architected a cloud-native wealth management portal on AWS',
        ]
        entries = split_experience_entries(lines)
        self.assertEqual([e['header'] for e in entries], [
            ['Lead Full-Stack Engineer', 'QuantCapital - New York, NY'],
            ['Senior Software Developer', 'FinFlow Solutions - Jersey City, NJ'],
        ])
        self.assertEqual([e['date'] for e in entries], [
            date(2022, 4, None, None, True), date(2018, 6, 2022, 3, False),
        ])
        self.assertEqual(entries[0]['description'], [
            'Engineered a real- time ledger system handling 50,000+ transactions per '
            'second using Node.js, reducing database write-lock contention by',
            '35% .',
        ])

    def test_a_role_line_between_the_two_halves_of_a_date(self):
        # From a real resume: the role was extracted between "06/2015 to" and "05/2018"
        lines = [
            '06/2015 to', 'Full-Stack Developer', '05/2018', 'LedgerLink -', 'Brooklyn, NY',
            '\u2022 Built and maintained internal administrative tools using React',
        ]
        entries = split_experience_entries(lines)
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]['date'], date(2015, 6, 2018, 5, False))
        self.assertEqual(entries[0]['header'], ['Full-Stack Developer', 'LedgerLink - Brooklyn, NY'])

    def test_role_then_company_and_place_then_dates(self):
        lines = [
            'Senior Salesforce Developer', 'CloudScale Solutions, San Francisco, CA',
            'February 2023 - Present',
            '\u2022 Refactored legacy Apex triggers into a consolidated framework, reducing',
            'CPU timeout exceptions by 42% in a high-concurrency environment',
            'processing 2M+ records monthly.',
        ]
        entries = split_experience_entries(lines)
        self.assertEqual(entries[0]['header'],
                         ['Senior Salesforce Developer', 'CloudScale Solutions, San Francisco, CA'])
        self.assertEqual(entries[0]['date'], date(2023, 2, None, None, True))
        # The uppercase continuation "CPU timeout..." can not be told from a new line,
        # so it stays a separate description line (nothing is lost)
        self.assertEqual(entries[0]['description'], [
            'Refactored legacy Apex triggers into a consolidated framework, reducing',
            'CPU timeout exceptions by 42% in a high-concurrency environment '
            'processing 2M+ records monthly.',
        ])

    def test_company_bar_place_then_dates_then_role(self):
        lines = ['APEX NEOTRUST I CHICAGO, IL', 'Jan 2022 - Present', 'Lead Mobile Engineer',
                 '\u2022 Architected a unified cross-platform mobile wallet']
        entries = split_experience_entries(lines)
        self.assertEqual(entries[0]['header'], ['APEX NEOTRUST I CHICAGO, IL', 'Lead Mobile Engineer'])

    def test_company_place_dates_then_role_then_a_plain_paragraph(self):
        lines = [
            'Charm City Linux, Baltimore, MD', 'September 2019 \u2013 Present', 'Trainee',
            'Attend a teaching group to obtain additional experience working with Linux',
            'Best Buy, Timonium, MD', 'July 2018 - Present', 'Sales Associate',
            'Provide excellent customer service by resolving customer concerns professionally',
        ]
        entries = split_experience_entries(lines)
        self.assertEqual([e['header'] for e in entries], [
            ['Charm City Linux, Baltimore, MD', 'Trainee'],
            ['Best Buy, Timonium, MD', 'Sales Associate'],
        ])
        self.assertEqual(entries[0]['description'],
                         ['Attend a teaching group to obtain additional experience working with Linux'])

    def test_the_date_can_sit_inside_a_header_line(self):
        lines = [
            'SENIOR UI/UX DEVELOPER', 'FinFlow Technologies I New York, NY I 2022 - Present',
            'Leading the UI/UX strategy for a B2B asset management platform, managing the transition.',
            '\u2022 Redesigned the primary trading dashboard',
        ]
        entries = split_experience_entries(lines)
        self.assertEqual(entries[0]['header'],
                         ['SENIOR UI/UX DEVELOPER', 'FinFlow Technologies I New York, NY'])
        self.assertEqual(entries[0]['date'], date(2022, None, None, None, True))
        self.assertEqual(len(entries[0]['description']), 2)

    def test_a_noisy_date_line_keeps_its_other_text(self):
        lines = ['Lead Full-Stack Engineer', 'Vertex Pay', 'El 03/2023 - Present \u00a9 New York, NY',
                 '\u2022 Directed the migration of core legacy monolithic services']
        entries = split_experience_entries(lines)
        self.assertEqual(entries[0]['date'], date(2023, 3, None, None, True))
        self.assertEqual(entries[0]['header'][:2], ['Lead Full-Stack Engineer', 'Vertex Pay'])

    def test_a_title_like_continuation_three_lines_above_a_header_stays_in_the_description(self):
        lines = [
            'Engineer', 'Acme Corp, Austin, TX', 'Jan 2020 - Dec 2021',
            '\u2022 Rewrote the cache layer so every page loads faster for users of the',
            'Mobile Web Application',
            'Developer', 'Beta Inc, Remote', 'Jan 2018 - Dec 2019',
        ]
        entries = split_experience_entries(lines)
        self.assertEqual(len(entries), 2)
        self.assertEqual(entries[0]['description'], [
            'Rewrote the cache layer so every page loads faster for users of the',
            'Mobile Web Application',
        ])
        self.assertEqual(entries[1]['header'], ['Developer', 'Beta Inc, Remote'])

    def test_no_date_means_no_entries(self):
        lines = ['Trainee', 'Charm City Linux, Baltimore, MD', 'September 20XX \u2013 Present',
                 'Attend a teaching group to obtain additional experience']
        self.assertEqual(split_experience_entries(lines), [])

    def test_empty_input(self):
        for lines in ([], [''], None):
            with self.subTest(lines=lines):
                self.assertEqual(split_experience_entries(lines), [])

    def test_letter_spaced_noise_does_not_hide_a_header_line(self):
        # From a real resume: stray spaces split words into fragments ("J e rse y Cit y")
        lines = ['06/2018 to 03/2022', 'Senior Software Developer', 'FinFlow Solutions -',
                 'J e rse y Cit y , NJ',
                 '\u2022 Architected a cloud-native wealth management portal on AWS']
        entries = split_experience_entries(lines)
        self.assertEqual(entries[0]['header'],
                         ['Senior Software Developer', 'FinFlow Solutions - J e rse y Cit y , NJ'])
        self.assertEqual(len(entries[0]['description']), 1)

    def test_a_role_starting_with_a_lowercase_brand_prefix_is_not_a_wrapped_line(self):
        # "iOS Developer" starts in lowercase but is a line of its own
        lines = ['FINTECH GLOBAL J New York, NY', 'iOS Developer', 'Jun 2018 - Dec 2021',
                 '\u2022 Built a mobile banking app']
        entries = split_experience_entries(lines)
        self.assertEqual(entries[0]['header'], ['FINTECH GLOBAL J New York, NY', 'iOS Developer'])

    def test_a_date_with_a_space_before_the_slash(self):
        # From a real resume: the end date was extracted as "12 /2018"
        lines = ['06/2016 to', '12 /2018', 'Software Developer', 'Innovatech Solutions -',
                 'Redmond, WA', '\u2022 Built and maintained RESTful microservices using Java']
        entries = split_experience_entries(lines)
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]['date'], date(2016, 6, 2018, 12, False))
        self.assertEqual(entries[0]['header'],
                         ['Software Developer', 'Innovatech Solutions - Redmond, WA'])