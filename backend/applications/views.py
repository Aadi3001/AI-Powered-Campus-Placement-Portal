from rest_framework import generics, permissions
from rest_framework.exceptions import ValidationError
from .models import Application
from .serializers import ApplicationSerializer, ApplicationStatusUpdateSerializer
from accounts.permissions import IsRecruiter, IsStudent
from notifications.utils import notify


class MyApplicationsView(generics.ListCreateAPIView):
    serializer_class = ApplicationSerializer
    permission_classes = [IsStudent]

    def get_queryset(self):
        return Application.objects.filter(
            student=self.request.user.student_profile
        ).select_related('job')

    def perform_create(self, serializer):
        student = self.request.user.student_profile
        job = serializer.validated_data['job']
        if not job.is_active:
            raise ValidationError('This job is no longer accepting applications.')
        if Application.objects.filter(student=student, job=job).exists():
            raise ValidationError("You have already applied to this job.")
        serializer.save(student=student)
        notify(
            job.recruiter.user,
            f'{student.full_name or student.user.username} applied for "{job.title}".',                f'/recruiter/jobs/{job.id}/applicants',
        )
        

class JobApplicantsView(generics.ListAPIView):
    """
    GET -> list all applications for a specific job,
    but only if the logged-in recruiter owns that job.
    """
    serializer_class = ApplicationSerializer
    permission_classes = [IsRecruiter]

    def get_queryset(self):
        job_id = self.kwargs['job_id']
        return Application.objects.filter(
            job_id=job_id,
            job__recruiter=self.request.user.recruiter_profile,
        )


class UpdateApplicationStatusView(generics.UpdateAPIView):
    """
    PATCH -> update the status of an application,
    but only if the logged-in recruiter owns the related job.
    """
    serializer_class = ApplicationStatusUpdateSerializer
    permission_classes = [IsRecruiter]

    def get_queryset(self):
        return Application.objects.filter(
            job__recruiter=self.request.user.recruiter_profile
        )

    def perform_update(self, serializer):
        old_status = serializer.instance.status
        application = serializer.save()
        if application.status != old_status:
            notify(
                application.student.user,
                f'Your application for "{application.job.title}" is now '
                f'{application.get_status_display()}.',
                '/student/applications',
            )