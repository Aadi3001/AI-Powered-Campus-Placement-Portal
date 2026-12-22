"""
Turns the lines of a resume section into suggested records.

These are SUGGESTIONS for the student to review, never saved on their own.
Unknown fields stay empty (None or ''): nothing is guessed.
"""
import re

from .resume_fields import (
    LEVEL_RES, find_date_ranges, find_levels, find_years, label_marks,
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