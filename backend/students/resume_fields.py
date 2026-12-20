"""
Pulls simple, predictable fields out of resume text with regular expressions.

PRIVACY: emails and phone numbers are detected only so they can be thrown
away before anything else reads the text. They are never stored in a parsed
draft and never used by any AI feature.

Regexes find SHAPES, not meaning, so each pattern has known limits (see below).
"""
import re

# local part, "@", domain, a dot and a 2+ letter ending
EMAIL_RE = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')

# A run of digits that may contain spaces, hyphens and brackets, optionally
# starting with "+" or "(". The digit COUNT is checked separately in code.
PHONE_RE = re.compile(r'(?<![\w.])\+?\(?\+?\d[\d\s\-()]{7,}\d(?![\w%])')

# 10 digits (an Indian mobile number) up to 13 (country code plus a leading 0)
MIN_PHONE_DIGITS = 10
MAX_PHONE_DIGITS = 13


def _is_phone(candidate):
    digits = sum(ch.isdigit() for ch in candidate)
    return MIN_PHONE_DIGITS <= digits <= MAX_PHONE_DIGITS


def find_contacts(text):
    """{'emails': [...], 'phones': [...]} found in the text."""
    text = text or ''
    return {
        'emails': EMAIL_RE.findall(text),
        'phones': [
            m.group().strip() for m in PHONE_RE.finditer(text) if _is_phone(m.group())
        ],
    }


def strip_contacts(text):
    """The text with emails and phone numbers removed. Everything else is untouched."""
    text = EMAIL_RE.sub('', text or '')
    return PHONE_RE.sub(lambda m: '' if _is_phone(m.group()) else m.group(), text)