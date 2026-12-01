from django.db.models import Count, Q
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsTPO
from applications.models import Application
from prediction.persistence import load_metadata
from recruiters.models import Company, Job, RecruiterProfile
from students.models import BRANCH_CHOICES, StudentProfile

from rest_framework import generics

from notifications.utils import notify
from .serializers import TpoJobSerializer, TpoRecruiterSerializer, TpoStudentSerializer

BRANCH_LABELS = dict(BRANCH_CHOICES)


class StatsView(APIView):
    """GET -> placement statistics for the TPO dashboard."""
    permission_classes = [IsTPO]

    def get(self, request):
        total_students = StudentProfile.objects.count()
        placed_students = (
            Application.objects.filter(status='SELECTED')
            .values('student').distinct().count()
        )

        application_status = {
            row['status']: row['n']
            for row in Application.objects.values('status').annotate(n=Count('id'))
        }

        by_branch = (
            StudentProfile.objects.values('branch')
            .annotate(
                total=Count('id', distinct=True),
                placed=Count(
                    'id', filter=Q(applications__status='SELECTED'), distinct=True
                ),
            )
            .order_by('-total')
        )

        top_companies = (
            Application.objects.filter(status='SELECTED')
            .exclude(job__recruiter__company__isnull=True)
            .values('job__recruiter__company__name')
            .annotate(selected=Count('id'))
            .order_by('-selected')[:5]
        )

        busiest_jobs = (
            Job.objects.annotate(
                applicants=Count('applications'),
                selected=Count('applications', filter=Q(applications__status='SELECTED')),
            )
            .select_related('recruiter__company')
            .order_by('-applicants')[:5]
        )

        try:
            metadata = load_metadata()
            model_info = {
                'features': metadata['features'],
                'rows_total': metadata['rows_total'],
                'rows_test_split': metadata['rows_test_split'],
                'test_metrics': metadata['test_metrics'],
                'baseline_metrics': metadata['baseline_metrics'],
                'saved_at': metadata['saved_at'],
                'note': metadata['note'],
            }
        except FileNotFoundError:
            model_info = None

        return Response({
            'totals': {
                'students': total_students,
                'recruiters': RecruiterProfile.objects.count(),
                'companies': Company.objects.count(),
                'jobs': Job.objects.count(),
                'open_jobs': Job.objects.filter(is_active=True).count(),
                'applications': Application.objects.count(),
            },
            'placement': {
                'students_placed': placed_students,
                'placement_rate': (
                    round(100 * placed_students / total_students, 1)
                    if total_students else 0
                ),
            },
            'application_status': application_status,
            'by_branch': [
                {
                    'branch': row['branch'] or 'NOT_SET',
                    'label': BRANCH_LABELS.get(row['branch'], 'Not set'),
                    'total': row['total'],
                    'placed': row['placed'],
                }
                for row in by_branch
            ],
            'top_companies': [
                {'company': row['job__recruiter__company__name'], 'selected': row['selected']}
                for row in top_companies
            ],
            'busiest_jobs': [
                {
                    'job': job.title,
                    'company': job.recruiter.company.name if job.recruiter.company else None,
                    'applicants': job.applicants,
                    'selected': job.selected,
                }
                for job in busiest_jobs
            ],
            'model': model_info,
        })


def recruiter_queryset():
    return (
        RecruiterProfile.objects.select_related('user', 'company')
        .annotate(job_count=Count('jobs'))
        .order_by('is_verified', 'full_name', 'id')  # unverified first
    )


def job_queryset():
    return (
        Job.objects.select_related('recruiter__company', 'recruiter__user')
        .annotate(
            applicants=Count('applications', distinct=True),
            selected=Count(
                'applications', filter=Q(applications__status='SELECTED'), distinct=True
            ),
        )
        .order_by('-created_at', '-id')
    )


class RecruiterListView(generics.ListAPIView):
    """GET -> all recruiters, unverified ones first."""
    serializer_class = TpoRecruiterSerializer
    permission_classes = [IsTPO]

    def get_queryset(self):
        return recruiter_queryset()


class RecruiterVerifyView(generics.UpdateAPIView):
    """PATCH -> approve or suspend a recruiter; the recruiter is notified."""
    serializer_class = TpoRecruiterSerializer
    permission_classes = [IsTPO]
    http_method_names = ['patch', 'options']

    def get_queryset(self):
        return recruiter_queryset()

    def perform_update(self, serializer):
        before = serializer.instance.is_verified
        profile = serializer.save()
        if profile.is_verified == before:
            return
        if profile.is_verified:
            notify(
                profile.user,
                'Your recruiter account was approved. You can now post jobs.',
                '/recruiter/jobs/new',
            )
        else:
            notify(
                profile.user,
                'Your recruiter account was suspended by the placement office.',
                '/recruiter/profile',
            )


class TpoJobListView(generics.ListAPIView):
    """GET -> every job with its applicant and selection counts."""
    serializer_class = TpoJobSerializer
    permission_classes = [IsTPO]

    def get_queryset(self):
        return job_queryset()


class TpoJobStatusView(generics.UpdateAPIView):
    """PATCH -> open or close a job; the recruiter is notified."""
    serializer_class = TpoJobSerializer
    permission_classes = [IsTPO]
    http_method_names = ['patch', 'options']

    def get_queryset(self):
        return job_queryset()

    def perform_update(self, serializer):
        before = serializer.instance.is_active
        job = serializer.save()
        if job.is_active != before:
            state = 'reopened' if job.is_active else 'closed'
            notify(
                job.recruiter.user,
                f'Your job "{job.title}" was {state} by the placement office.',
                '/recruiter/jobs',
            )


class TpoStudentListView(generics.ListAPIView):
    """GET -> students with application counts; filter with ?branch= and ?search=."""
    serializer_class = TpoStudentSerializer
    permission_classes = [IsTPO]

    def get_queryset(self):
        queryset = (
            StudentProfile.objects.select_related('user')
            .annotate(
                application_count=Count('applications', distinct=True),
                selection_count=Count(
                    'applications',
                    filter=Q(applications__status='SELECTED'),
                    distinct=True,
                ),
            )
            .order_by('full_name', 'id')
        )
        branch = self.request.query_params.get('branch')
        search = self.request.query_params.get('search')
        if branch:
            queryset = queryset.filter(branch=branch)
        if search:
            queryset = queryset.filter(
                Q(full_name__icontains=search) | Q(user__username__icontains=search)
            )
        return queryset