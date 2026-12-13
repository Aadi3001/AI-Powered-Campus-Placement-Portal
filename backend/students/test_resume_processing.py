import shutil
import tempfile
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings

from accounts.models import User
from recruiters.models import SkillTag
from students.models import Skill

TEMP_MEDIA = tempfile.mkdtemp()  # uploaded test files go here, not into backend/media


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class ResumeProcessingTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)

    def setUp(self):
        user = User.objects.create_user('stu', password='x', role='STUDENT')
        self.profile = user.student_profile
        self.profile.resume = SimpleUploadedFile(
            'resume.pdf', b'%PDF-1.4 fake', content_type='application/pdf'
        )

    def test_image_only_pdf_is_read_only_once(self):
        # An image-only PDF gives back no text at all
        with patch('students.models.extract_text_from_pdf', return_value='') as reader:
            self.profile.save()
            self.profile.save()
            self.profile.full_name = 'Someone'
            self.profile.save()
        self.assertEqual(reader.call_count, 1)

    def test_pdf_with_text_is_read_once_and_skills_added(self):
        SkillTag.objects.create(name='Python')
        with patch('students.models.extract_text_from_pdf',
                   return_value='Experienced in Python') as reader:
            self.profile.save()
            self.profile.save()
        self.assertEqual(reader.call_count, 1)
        self.assertEqual(list(self.profile.skills.values_list('name', flat=True)), ['Python'])

    def test_resume_does_not_add_a_skill_the_student_has_in_another_case(self):
        SkillTag.objects.create(name='Python')
        Skill.objects.create(student=self.profile, name='python')  # typed by hand
        with patch('students.models.extract_text_from_pdf',
                   return_value='Experienced in Python'):
            self.profile.save()
        self.assertEqual(self.profile.skills.count(), 1)