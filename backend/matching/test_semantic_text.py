import datetime

from django.test import TestCase

from accounts.models import User
from recruiters.models import Company, Job, SkillTag
from students.models import Certification, Internship, Project, Skill

from .semantic import build_job_text, build_student_text


class StudentTextTests(TestCase):
    def setUp(self):
        user = User.objects.create_user('stu', password='x', role='STUDENT')
        self.student = user.student_profile
        self.student.full_name = 'Zed Quill'
        self.student.phone_number = '9999912345'
        self.student.date_of_birth = datetime.date(2004, 5, 17)
        self.student.save()

    def add_everything(self):
        Skill.objects.create(student=self.student, name='Python')
        Skill.objects.create(student=self.student, name='django')
        Project.objects.create(
            student=self.student, title='Portal', description='Job matching site',
            technologies_used='Django, React',
        )
        Internship.objects.create(
            student=self.student, company_name='Secretco', role='Backend Intern',
            start_date=datetime.date(2025, 6, 1), description='Built REST APIs',
        )
        Certification.objects.create(
            student=self.student, title='Cloud Basics', issuing_organization='AcmeCert',
            issue_date=datetime.date(2025, 1, 1),
        )

    def test_includes_the_allowed_parts(self):
        self.add_everything()
        text = build_student_text(self.student)
        for expected in ('Python', 'django', 'Portal', 'Django, React',
                         'Backend Intern', 'Built REST APIs', 'Cloud Basics', 'AcmeCert'):
            self.assertIn(expected, text)

    def test_never_includes_personal_details(self):
        self.add_everything()
        text = build_student_text(self.student)
        for forbidden in ('Zed', 'Quill', '9999912345', '2004', 'stu', 'Secretco'):
            self.assertNotIn(forbidden, text)

    def test_empty_profile_gives_empty_text(self):
        self.assertEqual(build_student_text(self.student), '')

    def test_text_is_the_same_every_time(self):
        self.add_everything()
        self.assertEqual(build_student_text(self.student), build_student_text(self.student))


class JobTextTests(TestCase):
    def test_job_text_has_title_description_and_sorted_skills(self):
        rec = User.objects.create_user('rec', password='x', role='RECRUITER')
        job = Job.objects.create(
            recruiter=rec.recruiter_profile, title='Backend Developer',
            description='Build APIs.',
        )
        job.required_skills.set([
            SkillTag.objects.create(name='Python'),
            SkillTag.objects.create(name='Django'),
        ])
        text = build_job_text(job)
        self.assertIn('Backend Developer', text)
        self.assertIn('Build APIs.', text)
        self.assertIn('Required skills: Django, Python', text)