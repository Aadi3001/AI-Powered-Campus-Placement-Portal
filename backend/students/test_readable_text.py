from django.test import SimpleTestCase

from .utils import MIN_READABLE_CHARS, has_readable_text


class ReadableTextTests(SimpleTestCase):
    def test_empty_whitespace_and_none_are_unreadable(self):
        for text in ('', '   \n\t ', None):
            with self.subTest(text=text):
                self.assertFalse(has_readable_text(text))

    def test_the_limit_is_inclusive(self):
        self.assertFalse(has_readable_text('a' * (MIN_READABLE_CHARS - 1)))
        self.assertTrue(has_readable_text('a' * MIN_READABLE_CHARS))

    def test_spaces_and_newlines_do_not_count(self):
        # Longer than the limit in total, but too few real characters
        padded = 'a \n' * (MIN_READABLE_CHARS - 1)
        self.assertGreater(len(padded), MIN_READABLE_CHARS)
        self.assertFalse(has_readable_text(padded))