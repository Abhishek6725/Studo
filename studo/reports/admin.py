from django.contrib import admin
from .models import Student, Subject, AcademicRecord, BehaviorRecord, ReportCard

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['student_id', 'full_name', 'grade', 'parent_name', 'parent_email']
    list_filter = ['grade', 'created_at']
    search_fields = ['student_id', 'first_name', 'last_name', 'parent_name']
    ordering = ['grade', 'last_name']

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'code']
    search_fields = ['name', 'code']

@admin.register(AcademicRecord)
class AcademicRecordAdmin(admin.ModelAdmin):
    list_display = ['student', 'subject', 'term', 'year', 'marks', 'grade']
    list_filter = ['term', 'year', 'grade', 'subject']
    search_fields = ['student__first_name', 'student__last_name', 'subject__name']

@admin.register(BehaviorRecord)
class BehaviorRecordAdmin(admin.ModelAdmin):
    list_display = ['student', 'term', 'year', 'overall_behavior']
    list_filter = ['term', 'year', 'overall_behavior']
    search_fields = ['student__first_name', 'student__last_name']

@admin.register(ReportCard)
class ReportCardAdmin(admin.ModelAdmin):
    list_display = ['student', 'term', 'year', 'generated_by', 'generated_at', 'is_published']
    list_filter = ['term', 'year', 'is_published', 'generated_at']
    search_fields = ['student__first_name', 'student__last_name']