from django.urls import path

from .views import (
    RecruiterListView,
    RecruiterVerifyView,
    StatsView,
    TpoJobListView,
    TpoJobStatusView,
    TpoStudentListView,
)

urlpatterns = [
    path('stats/', StatsView.as_view(), name='tpo-stats'),
    path('recruiters/', RecruiterListView.as_view(), name='tpo-recruiters'),
    path('recruiters/<int:pk>/', RecruiterVerifyView.as_view(), name='tpo-recruiter-verify'),
    path('jobs/', TpoJobListView.as_view(), name='tpo-jobs'),
    path('jobs/<int:pk>/', TpoJobStatusView.as_view(), name='tpo-job-status'),
    path('students/', TpoStudentListView.as_view(), name='tpo-students'),
]