from django.urls import path
from . import views

app_name = "jobapp"

urlpatterns = [
    path('', views.home_view, name='home'),
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
    path('jobs/', views.job_list_view, name='job-list'),
    path('job/create/', views.create_job_view, name='create-job'),
    path('job/<int:id>/', views.single_job_view, name='single-job'),
    path('apply/<int:id>/', views.apply_job_view, name='apply-job'),
    path('bookmark/<int:id>/', views.job_bookmark_view, name='bookmark-job'),
    path('bookmark/delete/<int:id>/', views.delete_bookmark_view, name='delete-bookmark'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('job/delete/<int:id>/', views.delete_job_view, name='delete-job'),
    path('job/edit/<int:id>/', views.job_edit_view, name='edit-job'),
    path('job/<int:id>/applicants/', views.view_applicants, name='view-applicants'),

    # NLP / Resume Features
    path('upload-resume/', views.upload_resume_view, name='upload-resume'),
    path('analyze-resume/', views.analyze_resume_view, name='analyze-resume'),
]
