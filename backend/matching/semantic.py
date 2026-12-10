"""
Builds the text that is turned into embeddings for semantic matching.

PRIVACY RULE: only skills, projects, internships and certifications go in.
Never the name, date of birth, phone, email, or the raw resume text.
"""


def _line(label, *bits):
    """'Label: bit1. bit2' using only the non-empty bits; '' if all are empty."""
    kept = [b.strip() for b in bits if b and b.strip()]
    return f'{label}: ' + '. '.join(kept) if kept else ''


def build_student_text(student):
    parts = []

    skills = sorted((s.name for s in student.skills.all()), key=str.lower)
    if skills:
        parts.append('Skills: ' + ', '.join(skills))

    for p in student.projects.order_by('id'):
        parts.append(_line('Project', p.title, p.description,
                           f'Technologies {p.technologies_used}' if p.technologies_used else ''))

    for i in student.internships.order_by('id'):
        parts.append(_line('Internship', i.role, i.description))

    for c in student.certifications.order_by('id'):
        parts.append(_line('Certification', c.title, c.issuing_organization))

    return '\n'.join(p for p in parts if p)


def build_job_text(job):
    skills = sorted((t.name for t in job.required_skills.all()), key=str.lower)
    parts = [
        _line('Job', job.title, job.description),
        'Required skills: ' + ', '.join(skills) if skills else '',
    ]
    return '\n'.join(p for p in parts if p)