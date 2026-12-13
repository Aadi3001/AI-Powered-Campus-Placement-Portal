from rest_framework import serializers
from .models import StudentProfile
from .models import Education
from .models import Skill
from .models import Project
from .models import Internship
from .models import Certification
from .utils import has_readable_text


MAX_RESUME_BYTES = 5 * 1024 * 1024  # 5 MB


class StudentProfileSerializer(serializers.ModelSerializer):
    resume_status = serializers.SerializerMethodField()

    class Meta:
        model = StudentProfile
        fields = [
            'id', 'full_name', 'phone_number', 'date_of_birth',
            'degree', 'branch', 'graduation_year', 'cgpa',
            'resume', 'resume_text', 'resume_status', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'resume_text', 'created_at', 'updated_at']

    def get_resume_status(self, obj):
        if not obj.resume:
            return 'NONE'
        if has_readable_text(obj.resume_text):
            return 'READABLE'
        if obj.resume_processed:
            return 'UNREADABLE'
        return 'PENDING'

    def validate_resume(self, file):
        if file is None:
            return file
        if file.size > MAX_RESUME_BYTES:
            raise serializers.ValidationError('The file is too large (maximum 5 MB).')
        header = file.read(5)
        file.seek(0)
        if header != b'%PDF-':
            raise serializers.ValidationError('Please upload a valid PDF file.')
        return file

    def update(self, instance, validated_data):
        if 'resume' in validated_data:
            # A new resume was uploaded: clear the old text so it is read again
            instance.resume_text = ''
            instance.resume_processed = False
        return super().update(instance, validated_data)


class EducationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Education
        fields = [
            'id', 'level', 'institution', 'board_or_university',
            'percentage_or_cgpa', 'year_of_completion',
        ]


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ['id', 'name', 'proficiency']

    def validate_name(self, value):
        student = self.context['request'].user.student_profile
        if Skill.objects.filter(student=student, name__iexact=value).exists():
            raise serializers.ValidationError('You already have this skill.')
        return value


class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ['id', 'title', 'description', 'technologies_used', 'project_link']


class InternshipSerializer(serializers.ModelSerializer):
    class Meta:
        model = Internship
        fields = ['id', 'company_name', 'role', 'start_date', 'end_date', 'description']


class CertificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Certification
        fields = ['id', 'title', 'issuing_organization', 'issue_date', 'credential_url']