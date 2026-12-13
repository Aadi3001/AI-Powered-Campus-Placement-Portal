from rest_framework.test import APITestCase

from accounts.models import User
from students.models import Skill


class SkillCreateTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user('stu', password='x', role='STUDENT')
        self.other = User.objects.create_user('other', password='x', role='STUDENT')
        self.client.force_authenticate(user=self.user)

    def add(self, name):
        return self.client.post('/api/student/skills/', {'name': name}, format='json')

    def test_a_new_skill_is_created(self):
        self.assertEqual(self.add('Python').status_code, 201)

    def test_the_same_skill_in_another_case_is_refused(self):
        self.add('Python')
        for name in ('python', 'PYTHON', '  Python  '):
            with self.subTest(name=name):
                self.assertEqual(self.add(name).status_code, 400)
        self.assertEqual(
            Skill.objects.filter(student=self.user.student_profile).count(), 1
        )

    def test_another_student_may_have_the_same_skill(self):
        self.add('Python')
        self.client.force_authenticate(user=self.other)
        self.assertEqual(self.add('python').status_code, 201)