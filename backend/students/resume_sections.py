"""
Splits resume text into sections (Education, Skills, ...) by looking for
known heading names. Pure Python: no database, no PDF, no spaCy.

A line is a heading only if the WHOLE line (after normalising) is a known
heading name. That is why "Education Portal" (a project title) is not one.
"""
from collections import namedtuple

# key: which kind of section; heading: the line exactly as written in the resume;
# lines: the non-empty lines under it.
Section = namedtuple('Section', ['key', 'heading', 'lines'])

# Known heading names, lowercase, with "and" instead of "&".
# Built from sample resumes and common conventions, not from a large corpus.
HEADINGS = {
    'summary': [
        'summary', 'professional summary', 'career summary',
        'career objective', 'objective', 'about me',
        'profile', 'professional profile',
    ],
    # Recognised so the parser can IGNORE it later: date of birth, marital
    # status and similar details must never be used by the AI features.
    'personal': ['personal details', 'personal information'],
    # Recognised so these lines stay OUT of the section above them. Like
    # 'personal', the parser will ignore this section: contact details are
    # never stored or used by any AI feature.
    'contact': [
        'contact', 'contact information', 'contact details', 'contact info',
    ],
    'education': [
        'education', 'educational qualification', 'educational qualifications',
        'education qualification', 'academic qualification',
        'academic qualifications', 'academic background', 'academics',
    ],
    'experience': [
        'experience', 'work experience', 'professional experience',
        'relevant experience', 'internship', 'internships',
        'internship experience', 'employment history', 'work history',
        'training', 'relevant training',
    ],
    'projects': [
        'projects', 'academic projects', 'personal projects',
        'project work', 'key projects', 'relevant projects',
        'relevant information technology projects',
    ],
    'skills': [
        'skills', 'technical skills', 'key skills', 'core competencies',
        'it skills', 'technical proficiency',
        'technical skills and additional',
        'technical skills and additional information',
    ],
    'certifications': [
        'certifications', 'certification', 'certificates',
        'courses and certificates', 'courses and certifications',
        'licenses and certifications', 'licences and certifications',
        'training and certifications',
    ],
    'other': [
        'hobbies', 'interests', 'hobbies and interests', 'declaration',
        'achievements', 'awards', 'awards and achievements',
        'extracurricular activities', 'additional information',
    ],
}

# One lookup table: heading name -> section key
HEADING_TO_KEY = {
    name: key for key, names in HEADINGS.items() for name in names
}

# The same names with every space removed, for headings that the PDF broke
# apart ("C ERTIFICATES"). Tried only after the exact match fails.
HEADING_NO_SPACES = {
    name.replace(' ', ''): key for name, key in HEADING_TO_KEY.items()
}

# Characters stripped from both ends of a line before comparing:
# space : - _ * | . en dash, em dash, bullet
EDGE_CHARS = ' :-_*|.\u2013\u2014\u2022'


def normalise(line):
    """'  Courses & Certificates: ' -> 'courses and certificates'."""
    text = line.lower().replace('&', ' and ')
    text = ' '.join(text.split())
    return text.strip(EDGE_CHARS)


def heading_key(line):
    """The section a line is a heading for, or None. Spaces inside the line are ignored."""
    name = normalise(line)
    return HEADING_TO_KEY.get(name) or HEADING_NO_SPACES.get(name.replace(' ', ''))


def split_into_sections(text):
    """Returns a list of Section tuples, in the order they appear."""
    sections = []
    current = None

    for raw in (text or '').splitlines():
        line = raw.strip()
        if not line:
            continue

        key = heading_key(line)
        if key:
            current = Section(key, line, [])
            sections.append(current)
        else:
            if current is None:  # text before the first heading: name, contact
                current = Section('header', '', [])
                sections.append(current)
            current.lines.append(line)

    return sections