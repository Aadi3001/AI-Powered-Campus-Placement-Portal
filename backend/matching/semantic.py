"""
Builds the text that is turned into embeddings for semantic matching.

PRIVACY RULE: only skills, projects, internships and certifications go in.
Never the name, date of birth, phone, email, or the raw resume text.
"""

import hashlib
from functools import lru_cache

import numpy as np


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


MODEL_NAME = 'all-MiniLM-L6-v2'
_CACHE = {}   # text hash -> vector; cleared when the server restarts


@lru_cache(maxsize=1)
def get_model():
    """Loads the embedding model on first use, then reuses it."""
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(MODEL_NAME)


def default_embedder(texts):
    """texts (list of str) -> one vector (384 numbers) per text."""
    return get_model().encode(texts)


def embed_texts(texts, embedder=None, cache=None):
    """Vectors for the texts, computing only the ones not cached yet."""
    embedder = embedder or default_embedder
    cache = _CACHE if cache is None else cache

    keys = [hashlib.sha256(t.encode('utf-8')).hexdigest() for t in texts]
    to_compute = {k: t for k, t in zip(keys, texts) if k not in cache}
    if to_compute:
        vectors = embedder(list(to_compute.values()))
        for key, vector in zip(to_compute, vectors):
            cache[key] = np.asarray(vector, dtype=float)
    return [cache[k] for k in keys]


def cosine(a, b):
    """cos(A, B) = (A . B) / (|A| x |B|); 0.0 if either vector is all zeros."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    denominator = np.linalg.norm(a) * np.linalg.norm(b)
    if denominator == 0:
        return 0.0
    return float(np.dot(a, b) / denominator)


def semantic_similarity(student_text, job_text, embedder=None, cache=None):
    """
    Cosine similarity of the two texts' embeddings, rounded to 3 places.
    None when either text is empty (no information is not the same as 'unrelated').
    This is a similarity estimate, not a probability, and it assists the
    recruiter's review; it never makes a decision.
    """
    if not student_text.strip() or not job_text.strip():
        return None
    student_vec, job_vec = embed_texts([student_text, job_text], embedder, cache)
    return round(cosine(student_vec, job_vec), 3)