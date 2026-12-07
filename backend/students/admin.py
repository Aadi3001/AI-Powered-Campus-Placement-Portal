from django.contrib import admin

from .models import (
    Certification, Education, Internship, Project, Skill, StudentProfile,
)


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'user', 'branch', 'cgpa', 'graduation_year')
    list_filter = ('branch', 'graduation_year')
    search_fields = ('full_name', 'user__username')


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('name', 'proficiency', 'student')
    list_filter = ('proficiency',)
    search_fields = ('name', 'student__full_name')


admin.site.register(Education)
admin.site.register(Project)
admin.site.register(Internship)
admin.site.register(Certification)