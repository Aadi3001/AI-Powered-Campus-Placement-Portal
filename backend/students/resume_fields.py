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

# ---------------------------------------------------------------------------
# Years and date ranges
# ---------------------------------------------------------------------------

# A year from 1990 to 2049. \b (word boundary) stops it matching inside longer
# numbers such as 9000002025 or 411001.
YEAR_RE = re.compile(r'\b(?:199\d|20[0-4]\d)\b')

MONTHS = {
    'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6,
    'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12,
}
_MONTH = (
    r'(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|'
    r'aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)'
)
_YEAR = r'(?:199\d|20[0-4]\d)'
_ONGOING = r'(?:present|current|ongoing|till\s+date|till\s+now)'

# [month] year  (dash | to)  (ongoing word | [month] year)
RANGE_RE = re.compile(
    rf'(?<!\w)(?:(?P<m1>{_MONTH})\.?\s+)?(?P<y1>{_YEAR})'
    rf'\s*(?:-|\u2013|\u2014|to)\s*'
    rf'(?:(?P<ongoing>{_ONGOING})|(?:(?P<m2>{_MONTH})\.?\s+)?(?P<y2>{_YEAR}))'
    rf'(?!\w)',
    re.IGNORECASE,
)


def find_years(text):
    """Years (1990 to 2049) in the order they appear, as ints."""
    return [int(year) for year in YEAR_RE.findall(text or '')]


def _month_number(name):
    return MONTHS[name[:3].lower()] if name else None


def find_date_ranges(text):
    """
    Date ranges such as 'Jun 2025 - Aug 2025', '2023 - 2027' or 'Jan 2026 - Present'.
    Each is a dict: start_year, start_month, end_year, end_month, ongoing.
    A month that is not written is None; an ongoing range has no end.
    A range that ends before it starts is ignored.
    """
    ranges = []
    for match in RANGE_RE.finditer(text or ''):
        start_year = int(match.group('y1'))
        start_month = _month_number(match.group('m1'))
        ongoing = match.group('ongoing') is not None

        if ongoing:
            end_year = end_month = None
        else:
            end_year = int(match.group('y2'))
            end_month = _month_number(match.group('m2'))
            # An unknown month counts as the widest possible: start in January,
            # end in December, so a valid range is never judged to be reversed.
            if (end_year, end_month or 12) < (start_year, start_month or 1):
                continue

        ranges.append({
            'start_year': start_year,
            'start_month': start_month,
            'end_year': end_year,
            'end_month': end_month,
            'ongoing': ongoing,
        })
    return ranges