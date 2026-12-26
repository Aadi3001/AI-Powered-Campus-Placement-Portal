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

_NUM_MONTH = r'(?:1[0-2]|0?[1-9])'

# [month] year  (dash | to)  (ongoing word | [month] year)
# where "month" is a name (Jun, June) or a number before a slash (06/2025)
RANGE_RE = re.compile(
    rf'(?<!\w)(?:(?P<m1>{_MONTH})\.?\s+|(?P<n1>{_NUM_MONTH})\s?/\s?)?(?P<y1>{_YEAR})'
    rf'\s*(?:-|\u2013|\u2014|t\s?o)\s*'
    rf'(?:(?P<ongoing>{_ONGOING})|(?:(?P<m2>{_MONTH})\.?\s+|(?P<n2>{_NUM_MONTH})\s?/\s?)?(?P<y2>{_YEAR}))'
    rf'(?!\w)',
    re.IGNORECASE,
)


def find_years(text):
    """Years (1990 to 2049) in the order they appear, as ints."""
    return [int(year) for year in YEAR_RE.findall(text or '')]


def _month_number(name):
    return MONTHS[name[:3].lower()] if name else None


def _number(text):
    return int(text) if text else None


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
        start_month = _month_number(match.group('m1')) or _number(match.group('n1'))
        ongoing = match.group('ongoing') is not None

        if ongoing:
            end_year = end_month = None
        else:
            end_year = int(match.group('y2'))
            end_month = _month_number(match.group('m2')) or _number(match.group('n2'))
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

# ---------------------------------------------------------------------------
# Marks (CGPA, GPA, percentages)
# ---------------------------------------------------------------------------

_VALUE = r'(?P<value>\d{1,2}(?:\.\d{1,2})?)(?!\d)'
_SCALE_NUMBER = r'\d{1,2}(?:\.\d+)?'
_LABEL = r'(?P<label>c\.?g\.?p\.?a|gpa)'

# 88.5%  or  85 %
PERCENT_RE = re.compile(r'(?<![\w.])(?P<value>\d{1,3}(?:\.\d+)?)\s*%')

# CGPA: 8.40 / 10   (label first, scale optional)
LABEL_FIRST_RE = re.compile(
    rf'(?<![A-Za-z]){_LABEL}[\s:=\-]*{_VALUE}'
    rf'(?:\s*(?:/|out\s+of)\s*(?P<scale>{_SCALE_NUMBER})(?!\d))?(?!\s*%)',
    re.IGNORECASE,
)

# 8.7 CGPA  or  8.7 / 10 CGPA   (number first)
NUMBER_FIRST_RE = re.compile(
    rf'(?<![\w.]){_VALUE}'
    rf'(?:\s*/\s*(?P<scale>{_SCALE_NUMBER})(?!\d))?\s*{_LABEL}(?![A-Za-z])',
    re.IGNORECASE,
)

VALID_SCALES = (4.0, 5.0, 10.0)


def _grade_is_valid(value, scale):
    """A CGPA/GPA must be above 0 and fit its scale (10 when no scale is written)."""
    if value <= 0:
        return False
    if scale is None:
        return value <= 10
    return scale in VALID_SCALES and value <= scale


def find_marks(text):
    """
    Percentages and CGPA/GPA values, in the order they appear. Each is a dict:
      kind   'percentage', 'cgpa' or 'gpa'
      value  the number
      scale  100 for percentages; the written scale (10, 4, 5) or None if the
             resume does not say. A missing scale is never guessed.
      start  position in the text, so a later step can tell which level
             (10th, 12th, degree) the mark belongs to
    Numbers that do not fit a mark's range are dropped.

    LIMIT: this finds the SHAPE of a mark, not its meaning. "Improved speed by
    40%" looks like a percentage mark. Only call it on education lines.
    """
    text = text or ''
    found = []

    for m in PERCENT_RE.finditer(text):
        value = float(m.group('value'))
        if 0 < value <= 100:
            found.append({'kind': 'percentage', 'value': value, 'scale': 100.0,
                          'start': m.start(), 'end': m.end()})

    for pattern in (LABEL_FIRST_RE, NUMBER_FIRST_RE):
        for m in pattern.finditer(text):
            value = float(m.group('value'))
            scale = float(m.group('scale')) if m.group('scale') else None
            if not _grade_is_valid(value, scale):
                continue
            kind = 'cgpa' if m.group('label').lower().startswith('c') else 'gpa'
            found.append({'kind': kind, 'value': value, 'scale': scale,
                          'start': m.start(), 'end': m.end()})

    # Keep the earliest of any overlapping matches, then drop the helper field
    found.sort(key=lambda mark: mark['start'])
    marks, last_end = [], -1
    for mark in found:
        if mark['start'] >= last_end:
            marks.append(mark)
            last_end = mark.pop('end')
        else:
            mark.pop('end')
    return marks

# ---------------------------------------------------------------------------
# Education levels
# ---------------------------------------------------------------------------

# label -> keyword patterns. Each level is turned into one case-insensitive
# regex. (?-i:BE) means "BE" in capitals only, so the word "be" is not a degree.
LEVEL_KEYWORDS = {
    '10th': [
        r'10th', r'ssc', r's\.s\.c\.?', r'sslc', r'matriculation',
        r'(?<!higher )(?<!senior )secondary\s+school',
        r'class\s*(?:x|10)', r'grade\s*10',
    ],
    '12th': [
        r'12th', r'hsc', r'h\.s\.c\.?', r'xii', r'higher\s+secondary',
        r'senior\s+secondary', r'intermediate', r'class\s*(?:xii|12)',
        r'grade\s*12', r'pre[\s-]?university',
    ],
    'Diploma': [r'diploma', r'polytechnic'],
    "Bachelor's": [
        r'b\s?\.\s?e\.?', r'(?-i:BE)', r'b\.?\s?tech', r'b\.?\s?sc\.?',
        r'b\s?\.\s?s\.?', r'(?-i:BS)', r'bca', r'b\.?\s?com', r'b\.?\s?arch',
        r'bachelor',
    ],
    "Master's": [
        r'm\s?\.\s?e\.?', r'(?-i:(?<!, )ME)', r'm\.?\s?tech', r'm\.?\s?sc\.?',
        r'm\s?\.\s?s\.?', r'(?-i:(?<!, )MS)', r'mca', r'mba', r'master',
    ],
}

LEVEL_RES = {
    label: re.compile(
        r'(?<![A-Za-z0-9])(?:' + '|'.join(patterns) + r')(?![A-Za-z0-9])',
        re.IGNORECASE,
    )
    for label, patterns in LEVEL_KEYWORDS.items()
}


def find_levels(text):
    """Education level keywords as (position, label), in the order they appear."""
    found = [
        (m.start(), label)
        for label, pattern in LEVEL_RES.items()
        for m in pattern.finditer(text or '')
    ]
    return sorted(found)


def label_marks(text):
    """
    find_marks, plus a 'level' on each mark: the nearest level keyword written
    BEFORE it ("HSC", "B.Tech", "Diploma" ...), or None if there is none.
    A keyword written after its mark ("CGPA 8.4 (B.E.)") is not seen.
    """
    levels = find_levels(text)
    marks = find_marks(text)
    for mark in marks:
        before = [label for position, label in levels if position < mark['start']]
        mark['level'] = before[-1] if before else None
    return marks


# A line that is only a date or "Present": 2018, Jun 2018, 06/2018, Present
DATE_TOKEN_RE = re.compile(
    rf'^(?:(?:{_MONTH})\.?\s+|{_NUM_MONTH}\s?/\s?)?{_YEAR}$|^{_ONGOING}$', re.IGNORECASE
)