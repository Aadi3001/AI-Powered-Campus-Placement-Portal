from django.test import SimpleTestCase

from .semantic import cosine, semantic_similarity


class CosineTests(SimpleTestCase):
    def test_same_direction_is_one(self):
        self.assertAlmostEqual(cosine([1, 0], [1, 0]), 1.0)

    def test_perpendicular_is_zero(self):
        self.assertAlmostEqual(cosine([1, 0], [0, 1]), 0.0)

    def test_forty_five_degrees(self):
        self.assertAlmostEqual(cosine([1, 0], [1, 1]), 0.7071, places=3)

    def test_zero_vector_gives_zero(self):
        self.assertEqual(cosine([0, 0], [1, 1]), 0.0)


class SemanticSimilarityTests(SimpleTestCase):
    """A fake embedder stands in for the real model: no download, no torch."""

    def setUp(self):
        self.calls = []

        def fake_embedder(texts):
            self.calls.append(list(texts))
            return [[1.0, 0.0] if 'python' in t.lower() else [0.0, 1.0] for t in texts]

        self.embedder = fake_embedder

    def test_similar_texts_score_high_and_different_texts_low(self):
        same = semantic_similarity('Skills: Python', 'Job: Python dev',
                                   self.embedder, cache={})
        different = semantic_similarity('Skills: Welding', 'Job: Python dev',
                                        self.embedder, cache={})
        self.assertEqual(same, 1.0)
        self.assertEqual(different, 0.0)

    def test_empty_text_gives_none_and_skips_the_model(self):
        self.assertIsNone(semantic_similarity('', 'Job: Python dev', self.embedder, cache={}))
        self.assertIsNone(semantic_similarity('Skills: Python', '   ', self.embedder, cache={}))
        self.assertEqual(self.calls, [])

    def test_cache_avoids_embedding_the_same_text_twice(self):
        cache = {}
        semantic_similarity('Skills: Python', 'Job: Python dev', self.embedder, cache)
        semantic_similarity('Skills: Python', 'Job: Python dev', self.embedder, cache)
        self.assertEqual(len(self.calls), 1)