from unittest.mock import Mock, patch

from django.test import override_settings

from applications.tests import ApplicationTestBase, make_student


def fake_embedder(texts):
    return [[1.0, 0.0] if 'python' in t.lower() else [0.0, 1.0] for t in texts]


def broken_embedder(texts):
    raise RuntimeError('model missing')


class SemanticReportTests(ApplicationTestBase):
    def setUp(self):
        super().setUp()
        for user in (self.stu1, self.stu2, self.stu3, self.stu4):
            self.apply(user)

    def get_report(self, enabled=True, embedder=fake_embedder):
        self.client.force_authenticate(user=self.rec1)
        with override_settings(SEMANTIC_MATCHING_ENABLED=enabled), \
                patch('matching.semantic.default_embedder', embedder), \
                patch.dict('matching.semantic._CACHE', clear=True):
            return self.client.get(f'/api/matching/jobs/{self.job.id}/report/')

    def names(self, response):
        return [row['student_name'] for row in response.data]

    def test_every_row_has_a_semantic_score_and_ranking_is_unchanged(self):
        response = self.get_report()
        self.assertEqual(response.status_code, 200)
        self.assertTrue(all(row['semantic_similarity'] == 1.0 for row in response.data))
        self.assertEqual(
            self.names(response),
            ['Student One', 'Student Four', 'Student Two', 'Student Three'],
        )

    def test_a_student_with_no_profile_text_gets_none(self):
        self.apply(make_student('stu5', 'Student Five', '8.0', []))
        response = self.get_report()
        row = next(r for r in response.data if r['student_name'] == 'Student Five')
        self.assertIsNone(row['semantic_similarity'])

    def test_a_broken_model_does_not_break_the_report(self):
        with self.assertLogs('matching.views', level='ERROR'):
            response = self.get_report(embedder=broken_embedder)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(all(row['semantic_similarity'] is None for row in response.data))
        self.assertEqual(
            self.names(response),
            ['Student One', 'Student Four', 'Student Two', 'Student Three'],
        )

    def test_switched_off_never_touches_the_model(self):
        spy = Mock(side_effect=fake_embedder)
        response = self.get_report(enabled=False, embedder=spy)
        self.assertTrue(all(row['semantic_similarity'] is None for row in response.data))
        spy.assert_not_called()