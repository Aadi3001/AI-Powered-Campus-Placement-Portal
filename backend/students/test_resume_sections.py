from django.test import SimpleTestCase

from .resume_sections import split_into_sections


def keys(sections):
    return [s.key for s in sections]


class SplitIntoSectionsTests(SimpleTestCase):
    def test_splits_at_known_headings_in_order(self):
        text = (
            'Riya Example\nriya@example.com\n'
            'EDUCATION\nB.E. IT, 2027\nCGPA 8.4\n'
            'SKILLS\nPython, Django\n'
        )
        sections = split_into_sections(text)
        self.assertEqual(keys(sections), ['header', 'education', 'skills'])
        self.assertEqual(sections[0].lines, ['Riya Example', 'riya@example.com'])
        self.assertEqual(sections[1].heading, 'EDUCATION')
        self.assertEqual(sections[1].lines, ['B.E. IT, 2027', 'CGPA 8.4'])
        self.assertEqual(sections[2].lines, ['Python, Django'])

    def test_no_header_section_when_text_starts_with_a_heading(self):
        sections = split_into_sections('Education\nB.E. IT\n')
        self.assertEqual(keys(sections), ['education'])

    def test_case_colons_and_ampersand_are_ignored(self):
        for heading in ('education', 'EDUCATION', 'Education:', '  Education :  '):
            with self.subTest(heading=heading):
                sections = split_into_sections(f'{heading}\nB.E. IT\n')
                self.assertEqual(keys(sections), ['education'])
        sections = split_into_sections('Courses & Certificates:\nCloud basics\n')
        self.assertEqual(keys(sections), ['certifications'])

    def test_other_names_map_to_the_same_section(self):
        names = {
            'Academic Background': 'education',
            'Educational Qualification': 'education',
            'Internships': 'experience',
            'Work Experience': 'experience',
            'Personal Projects': 'projects',
            'Core Competencies': 'skills',
            'Technical Skills': 'skills',
            'Licenses and Certifications': 'certifications',
            'Career Objective': 'summary',
            'Personal Details': 'personal',
            'Hobbies': 'other',
        }
        for heading, key in names.items():
            with self.subTest(heading=heading):
                sections = split_into_sections(f'{heading}\nsome line\n')
                self.assertEqual(keys(sections), [key])
                self.assertEqual(sections[0].heading, heading)
                self.assertEqual(sections[0].lines, ['some line'])

    def test_lines_that_only_contain_a_heading_word_are_not_headings(self):
        text = 'Projects\nEducation Portal\n- Experience with Django\nSkills Tracker\n'
        sections = split_into_sections(text)
        self.assertEqual(keys(sections), ['projects'])
        self.assertEqual(len(sections[0].lines), 3)

    def test_text_without_headings_is_all_header(self):
        sections = split_into_sections('just\nsome lines')
        self.assertEqual(keys(sections), ['header'])
        self.assertEqual(sections[0].lines, ['just', 'some lines'])

    def test_empty_text_gives_no_sections(self):
        for text in ('', '   \n\n', None):
            with self.subTest(text=text):
                self.assertEqual(split_into_sections(text), [])

    def test_blank_lines_are_dropped(self):
        sections = split_into_sections('Skills\n\nPython\n\n\nSQL\n')
        self.assertEqual(sections[0].lines, ['Python', 'SQL'])

    def test_a_repeated_kind_of_section_stays_separate_and_in_order(self):
        sections = split_into_sections('Hobbies\nChess\nDeclaration\nTrue.\n')
        self.assertEqual(keys(sections), ['other', 'other'])

    def test_headings_seen_in_real_sample_resumes(self):
        names = {
            'RELEVANT INFORMATION TECHNOLOGY PROJECTS': 'projects',
            'Relevant Projects': 'projects',
            'Relevant Experience': 'experience',
            'RELEVANT TRAINING': 'experience',
            'Training': 'experience',
        }
        for heading, key in names.items():
            with self.subTest(heading=heading):
                sections = split_into_sections(f'{heading}\nsome line\n')
                self.assertEqual(keys(sections), [key])
                self.assertEqual(sections[0].lines, ['some line'])
    
    def test_headings_seen_in_the_second_batch_of_real_resumes(self):
        names = {
            'TECHNICAL SKILLS & ADDITIONAL': 'skills',
            'Technical Skills & Additional Information': 'skills',
            'ADDITIONAL INFORMATION': 'other',
        }
        for heading, key in names.items():
            with self.subTest(heading=heading):
                sections = split_into_sections(f'{heading}\nsome line\n')
                self.assertEqual(keys(sections), [key])
                self.assertEqual(sections[0].lines, ['some line'])

    def test_contact_headings_are_recognised(self):
        for heading in ('CONTACT', 'Contact Information', 'CONTACT DETAILS', 'Contact Info'):
            with self.subTest(heading=heading):
                sections = split_into_sections(f'{heading}\nsome line\n')
                self.assertEqual(keys(sections), ['contact'])
                self.assertEqual(sections[0].lines, ['some line'])

    def test_a_contact_block_after_experience_does_not_leak_into_it(self):
        text = 'Experience\nSenior Developer\nCONTACT\nSan Francisco, CA\nSKILLS\nPython\n'
        sections = split_into_sections(text)
        self.assertEqual(keys(sections), ['experience', 'contact', 'skills'])
        self.assertEqual(sections[0].lines, ['Senior Developer'])
        self.assertEqual(sections[1].lines, ['San Francisco, CA'])

    def test_profile_headings_are_a_summary(self):
        for heading in ('PROFILE', 'Profile', 'Professional Profile'):
            with self.subTest(heading=heading):
                sections = split_into_sections(f'{heading}\nsome line\n')
                self.assertEqual(keys(sections), ['summary'])
                self.assertEqual(sections[0].lines, ['some line'])

    def test_training_and_certifications_is_still_certifications(self):
        sections = split_into_sections('Training and Certifications\nsome line\n')
        self.assertEqual(keys(sections), ['certifications'])

    def test_a_stray_space_inside_a_heading(self):
        for heading, key in (
            ('C ERTIFICATES', 'certifications'),
            ('E DUCATION', 'education'),
            ('PROFESSIONAL EXPERI ENCE', 'experience'),
            ('Tech nical Skills', 'skills'),
            ('PRO JECTS:', 'projects'),
        ):
            with self.subTest(heading=heading):
                sections = split_into_sections(f'{heading}\nsome line\n')
                self.assertEqual(keys(sections), [key])
                self.assertEqual(sections[0].lines, ['some line'])

    def test_the_certificates_heading_from_a_real_resume_ends_experience(self):
        text = (
            'EXPERIENCE\nLead Engineer\nC ERTIFICATES\n'
            'AWS Certified Solutions Architect - Associate (Issued 2024)\n'
        )
        sections = split_into_sections(text)
        self.assertEqual(keys(sections), ['experience', 'certifications'])
        self.assertEqual(sections[0].lines, ['Lead Engineer'])

    def test_ordinary_lines_are_still_not_headings(self):
        for line in ('Skills Tracker', 'Education Portal', 'Experience with Django',
                     'C ertificates and more', 'Contact lenses'):
            with self.subTest(line=line):
                sections = split_into_sections(f'Projects\n{line}\n')
                self.assertEqual(keys(sections), ['projects'])
                self.assertEqual(sections[0].lines, [line])