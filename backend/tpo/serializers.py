from rest_framework import serializers

from recruiters.models import Job, RecruiterProfile
from students.models import StudentProfile


class TpoRecruiterSerializer(serializers.ModelSerializer):
    """Only is_verified can be changed; everything else is for display."""
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.CharField(source='user.email', read_only=True)
    company_name = serializers.CharField(
        source='company.name', read_only=True, allow_null=True
    )
    job_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = RecruiterProfile
        fields = [
            'id', 'username', 'email', 'full_name', 'designation',
            'company_name', 'job_count', 'is_verified',
        ]
        read_only_fields = ['id', 'full_name', 'designation']


class TpoJobSerializer(serializers.ModelSerializer):
    """Only is_active can be changed (opening or closing the drive)."""
    company_name = serializers.CharField(
        source='recruiter.company.name', read_only=True, allow_null=True
    )
    recruiter_name = serializers.CharField(source='recruiter.full_name', read_only=True)
    applicants = serializers.IntegerField(read_only=True)
    selected = serializers.IntegerField(read_only=True)

    class Meta:
        model = Job
        fields = [
            'id', 'title', 'company_name', 'recruiter_name', 'location',
            'applicants', 'selected', 'is_active', 'created_at',
        ]
        read_only_fields = ['id', 'title', 'location', 'created_at']


class TpoStudentSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    application_count = serializers.IntegerField(read_only=True)
    selection_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = StudentProfile
        fields = [
            'id', 'username', 'full_name', 'branch', 'cgpa', 'graduation_year',
            'application_count', 'selection_count',
        ]
        read_only_fields = fields