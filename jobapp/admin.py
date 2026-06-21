from django.contrib import admin
from .models import Job, Applicant, BookmarkJob


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'location', 'job_type', 'salary', 'last_date')
    list_filter = ('job_type',)
    search_fields = ('title', 'location')


@admin.register(Applicant)
class ApplicantAdmin(admin.ModelAdmin):
    list_display = ('job', 'user')
    search_fields = ('job__title', 'user__username')


@admin.register(BookmarkJob)
class BookmarkJobAdmin(admin.ModelAdmin):
    list_display = ('job', 'user')
