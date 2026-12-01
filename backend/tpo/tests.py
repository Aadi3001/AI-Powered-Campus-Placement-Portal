from accounts.models import User
from applications.tests import PASSWORD, ApplicationTestBase
from notifications.models import Notification


class TpoManagementTests(ApplicationTestBase):
    def setUp(self):
        super().setUp()
        self.tpo = User.objects.create_user('tpo', password=PASSWORD, role='TPO')

    def test_tpo_lists_recruiters_unverified_first(self):
        profile = self.rec2.recruiter_profile
        profile.is_verified = True
        profile.save()
        self.client.force_authenticate(user=self.tpo)
        response = self.client.get('/api/tpo/recruiters/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual([r['is_verified'] for r in response.data], [False, True])

    def test_verifying_a_recruiter_notifies_them_only_once(self):
        url = f'/api/tpo/recruiters/{self.rec1.recruiter_profile.id}/'
        self.client.force_authenticate(user=self.tpo)
        response = self.client.patch(url, {'is_verified': True}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['is_verified'])
        self.client.patch(url, {'is_verified': True}, format='json')
        notes = Notification.objects.filter(user=self.rec1)
        self.assertEqual(notes.count(), 1)
        self.assertIn('approved', notes.get().message)

    def test_recruiter_cannot_verify_themselves(self):
        profile = self.rec1.recruiter_profile
        self.client.force_authenticate(user=self.rec1)
        response = self.client.patch(
            '/api/recruiter/profile/', {'is_verified': True}, format='json'
        )
        self.assertEqual(response.status_code, 200)
        profile.refresh_from_db()
        self.assertFalse(profile.is_verified)
        response = self.client.patch(
            f'/api/tpo/recruiters/{profile.id}/', {'is_verified': True}, format='json'
        )
        self.assertEqual(response.status_code, 403)

    def test_tpo_sees_all_jobs_with_counts(self):
        self.apply(self.stu1)
        selected = self.apply(self.stu2)
        selected.status = 'SELECTED'
        selected.save()
        self.client.force_authenticate(user=self.tpo)
        response = self.client.get('/api/tpo/jobs/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        row = response.data[0]
        self.assertEqual(row['applicants'], 2)
        self.assertEqual(row['selected'], 1)
        self.assertEqual(row['company_name'], 'Acme')

    def test_tpo_can_close_a_job_and_the_recruiter_is_notified(self):
        self.client.force_authenticate(user=self.tpo)
        response = self.client.patch(
            f'/api/tpo/jobs/{self.job.id}/', {'is_active': False}, format='json'
        )
        self.assertEqual(response.status_code, 200)
        self.job.refresh_from_db()
        self.assertFalse(self.job.is_active)
        self.assertIn('closed', Notification.objects.get(user=self.rec1).message)

    def test_students_list_filters_and_counts(self):
        profile = self.stu2.student_profile
        profile.branch = 'CSE'
        profile.save()
        application = self.apply(self.stu1)
        application.status = 'SELECTED'
        application.save()
        self.client.force_authenticate(user=self.tpo)

        everyone = self.client.get('/api/tpo/students/').data
        self.assertEqual(len(everyone), 4)
        rows = {r['full_name']: r for r in everyone}
        self.assertEqual(rows['Student One']['application_count'], 1)
        self.assertEqual(rows['Student One']['selection_count'], 1)
        self.assertEqual(rows['Student Two']['application_count'], 0)

        by_branch = self.client.get('/api/tpo/students/?branch=CSE').data
        self.assertEqual([r['full_name'] for r in by_branch], ['Student Two'])

        by_name = self.client.get('/api/tpo/students/?search=four').data
        self.assertEqual([r['full_name'] for r in by_name], ['Student Four'])

    def test_only_the_tpo_can_use_these_endpoints(self):
        urls = ['/api/tpo/recruiters/', '/api/tpo/jobs/', '/api/tpo/students/']
        for user in (self.stu1, self.rec1):
            self.client.force_authenticate(user=user)
            for url in urls:
                with self.subTest(user=user.username, url=url):
                    self.assertEqual(self.client.get(url).status_code, 403)