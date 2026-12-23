"""
Turns the lines of a resume section into suggested records.

These are SUGGESTIONS for the student to review, never saved on their own.
Unknown fields stay empty (None or ''): nothing is guessed.
"""
import re

from .resume_fields import (
    LEVEL_RES, MONTHS, YEAR_RE, find_date_ranges, find_levels, find_years, label_marks,
)

DEGREE_LEVELS = ('Diploma', "Bachelor's", "Master's")
SCHOOL_LEVELS = ('10th', '12th')

# A line is an institution line if one of its parts contains one of these words
INSTITUTION_RE = re.compile(
    r'\b(?:university|college|institute|school|academy|polytechnic)\b', re.IGNORECASE
)
# Parts of a line are separated by commas, bars, brackets and spaced dashes
PART_SPLIT_RE = re.compile(r'[,|()]|\s[-\u2013\u2014](?:\s|$)|\s[IJ]\s')


def _is_school_phrase(text):
    """'Higher Secondary School: 85%' names a level, not an institution."""
    return any(LEVEL_RES[label].search(text) for label in SCHOOL_LEVELS)


def _institution_in(line):
    for part in (p.strip() for p in PART_SPLIT_RE.split(line)):
        if part and INSTITUTION_RE.search(part) and not _is_school_phrase(part):
            return part
    return ''


def _has_degree_level(line):
    return any(label in DEGREE_LEVELS for _, label in find_levels(line))


def _group_lines(lines):
    """
    Cuts the education lines into one group per degree or institution. A new
    group starts when a line brings a second institution, or a second degree,
    into the current group. That handles both "institution first" and
    "degree first" layouts.
    """
    groups, current = [], []
    has_institution = has_degree = False
    for line in lines:
        line_institution = bool(_institution_in(line))
        line_degree = _has_degree_level(line)
        if current and (
            (line_institution and has_institution) or (line_degree and has_degree)
        ):
            groups.append(current)
            current, has_institution, has_degree = [], False, False
        current.append(line)
        has_institution = has_institution or line_institution
        has_degree = has_degree or line_degree
    if current:
        groups.append(current)
    return groups


def _completion_year(text):
    ranges = find_date_ranges(text)
    if ranges:
        ends = [r['end_year'] for r in ranges if not r['ongoing']]
        return max(ends) if ends else None
    years = find_years(text)
    return max(years) if years else None


def _mark(mark):
    return None if mark is None else {
        'kind': mark['kind'], 'value': mark['value'], 'scale': mark['scale'],
    }


def parse_education(lines):
    """
    Suggested education entries from the lines of an education section. Each is
    {level, institution, year_of_completion, mark}. A mark that belongs to a
    school level (10th, 12th) becomes its own entry without an institution.
    """
    lines = [line.strip() for line in (lines or []) if line and line.strip()]
    entries = []
    for group in _group_lines(lines):
        text = '\n'.join(group)
        degree_levels = [label for _, label in find_levels(text) if label in DEGREE_LEVELS]
        degree_level = degree_levels[0] if degree_levels else None
        institution = next((i for i in map(_institution_in, group) if i), '')
        marks = label_marks(text)
        degree_mark = next(
            (m for m in marks if degree_level and m['level'] == degree_level), None
        )

        if institution or degree_level:
            entries.append({
                'level': degree_level,
                'institution': institution,
                'year_of_completion': _completion_year(text),
                'mark': _mark(degree_mark),
            })
        for m in marks:
            if m is degree_mark or (degree_level and m['level'] == degree_level):
                continue
            entries.append({
                'level': m['level'], 'institution': '',
                'year_of_completion': None, 'mark': _mark(m),
            })
    return entries

# ---------------------------------------------------------------------------
# Certifications
# ---------------------------------------------------------------------------

# Leading words that name the body that issued a certificate. A short curated
# list, not a complete one; unknown issuers stay empty.
KNOWN_ISSUERS = {
    'aws': 'AWS', 'amazon': 'Amazon', 'google': 'Google', 'microsoft': 'Microsoft',
    'oracle': 'Oracle', 'meta': 'Meta', 'mongodb': 'MongoDB', 'hashicorp': 'HashiCorp',
    'cisco': 'Cisco', 'ibm': 'IBM', 'salesforce': 'Salesforce', 'comptia': 'CompTIA',
    'coursera': 'Coursera', 'udemy': 'Udemy', 'nptel': 'NPTEL',
}

# Words that start a sentence about work done, so the line is not a certificate name
ACTION_VERBS = {
    'authored', 'built', 'developed', 'led', 'managed', 'designed', 'implemented',
    'created', 'improved', 'reduced', 'increased', 'delivered', 'achieved', 'wrote',
    'worked', 'collaborated', 'maintained', 'optimized', 'automated', 'architected',
    'migrated', 'integrated', 'established', 'coordinated', 'introduced', 'trained',
    'responsible', 'focus', 'attend', 'obtain',
}

# Bullet characters (and private-use symbol glyphs) at the start of a line
_BULLET_START_RE = re.compile(
    r'^[\s\u2022\u25aa\u25a0\u25e6\u2023\u25cf\u25cb*\-\u2013\u2014\ue000-\uf8ff]+'
)
_TRAILING_PAREN_RE = re.compile(r'\(([^()]*)\)\s*$')
_TRAILING_YEAR_RE = re.compile(r'[,\s\-]*\b(?:199\d|20[0-4]\d)\b\s*$')
_DATE_WORDS = {'present', 'current', 'ongoing', 'to', 'till', 'date', 'now'}
_LINE_ENDS_OPEN = ('-', ':', ',', '(')


def _clean_line(line):
    return _BULLET_START_RE.sub('', line or '').strip()


def _join_wrapped_lines(lines):
    """A line continues onto the next if it ends in - : , ( or the next starts in lowercase."""
    joined = []
    for line in lines:
        if joined and (joined[-1].endswith(_LINE_ENDS_OPEN) or line[:1].islower()):
            joined[-1] = f'{joined[-1]} {line}'
        else:
            joined.append(line)
    return joined


def _is_date_only(text):
    words = re.findall(r'[A-Za-z]+', text)
    has_digit = any(ch.isdigit() for ch in text)
    return has_digit and all(
        w.lower() in _DATE_WORDS or (w[:3].lower() in MONTHS and len(w) <= 9) for w in words
    )


def _looks_like_a_title(text):
    words = text.split()
    return (
        2 <= len(words) <= 12
        and not text.endswith('.')
        and words[0].lower().strip(':') not in ACTION_VERBS
        and not _is_date_only(text)
    )


def _issuer_like(text):
    """Two or more words and no digits: 'Example Academy' yes, 'CKA' and 'SAP- CO2' no."""
    return len(text.split()) >= 2 and not any(ch.isdigit() for ch in text)


def _parse_certification(text):
    years = [int(y) for y in YEAR_RE.findall(text)]
    year = years[-1] if years else None
    issuer = ''

    match = _TRAILING_PAREN_RE.search(text)
    if match:
        parts = [p.strip() for p in match.group(1).split(',')]
        rest = ', '.join(p for p in parts if p and not YEAR_RE.fullmatch(p))
        if not rest:                      # "(2025)": only a year
            text = text[:match.start()].strip()
        elif _issuer_like(rest):          # "(Example Academy)" or "(Example Cloud, 2025)"
            issuer, text = rest, text[:match.start()].strip()
        # otherwise an exam code such as "(CKA)": it stays in the title

    text = _TRAILING_YEAR_RE.sub('', text).strip()

    if not issuer:
        for separator in (' - ', ' \u2013 ', ' \u2014 ', ' | '):
            head, found, tail = text.rpartition(separator)
            if found and _issuer_like(tail.strip()):
                issuer, text = tail.strip(), head.strip()
                break

    if not issuer:
        first_word = text.split()[0].lower() if text.split() else ''
        issuer = KNOWN_ISSUERS.get(first_word, '')

    return {'title': text, 'issuing_organization': issuer, 'year': year}


def parse_certifications(lines):
    """
    Suggested certification entries: {title, issuing_organization, year}.
    Lines that do not look like a certificate name are skipped. The issuer is
    left empty when it can not be found; nothing is guessed.
    """
    cleaned = [_clean_line(line) for line in (lines or [])]
    cleaned = [line for line in cleaned if any(ch.isalnum() for ch in line)]
    return [
        _parse_certification(line)
        for line in _join_wrapped_lines(cleaned)
        if _looks_like_a_title(line)
    ]