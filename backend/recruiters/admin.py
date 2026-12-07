from django.contrib import admin

from .models import Company, Job, RecruiterProfile, SkillTag


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ('name', 'industry', 'website')
    search_fields = ('name', 'industry')


@admin.register(RecruiterProfile)
class RecruiterProfileAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'user', 'company', 'is_verified')
    list_filter = ('is_verified',)
    search_fields = ('full_name', 'user__username', 'company__name')


@admin.register(SkillTag)
class SkillTagAdmin(admin.ModelAdmin):
    search_fields = ('name',)


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'recruiter', 'location', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('title', 'recruiter__full_name', 'recruiter__company__name')