from django.test import SimpleTestCase

from .resume_fields import find_contacts, strip_contacts


class ContactTests(SimpleTestCase):
    def test_finds_an_email(self):
        found = find_contacts('Reach me at riya.example@example.com today')
        self.assertEqual(found['emails'], ['riya.example@example.com'])
        self.assertEqual(found['phones'], [])

    def test_finds_phone_numbers_in_common_formats(self):
        for text in (
            'riya.example@example.com | +91 90000 00001 | Pune',
            '+91-9000000001',
            '09000000001',
            '9000000001',
            'Phone: (+91) 90000 00001',
        ):
            with self.subTest(text=text):
                self.assertEqual(len(find_contacts(text)['phones']), 1)

    def test_years_and_marks_are_not_phone_numbers(self):
        for text in (
            'B.E. in Information Technology, 2027',
            'CGPA: 8.40 / 10',
            'HSC: 88.5%, SSC: 91.2%',
            'Jun 2025 - Aug 2025',
            '2025-2027',
        ):
            with self.subTest(text=text):
                self.assertEqual(find_contacts(text)['phones'], [])

    def test_strip_contacts_removes_them_and_keeps_the_rest(self):
        line = 'riya.example@example.com | +91 90000 00001 | Pune'
        cleaned = strip_contacts(line)
        self.assertNotIn('@', cleaned)
        self.assertNotIn('90000', cleaned)
        self.assertIn('Pune', cleaned)

    def test_strip_contacts_leaves_normal_text_untouched(self):
        line = 'B.E. in Information Technology, 2027 - CGPA 8.4'
        self.assertEqual(strip_contacts(line), line)

    def test_empty_and_none_are_safe(self):
        for text in ('', None):
            with self.subTest(text=text):
                self.assertEqual(find_contacts(text), {'emails': [], 'phones': []})
                self.assertEqual(strip_contacts(text), '')