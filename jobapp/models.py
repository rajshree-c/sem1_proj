from django.db import models
from django.contrib.auth import get_user_model
from ckeditor.fields import RichTextField
from django.conf import settings
from account.models import User
from django.utils import timezone

User = get_user_model()


JOB_TYPE = (
    ('1', "Full Time"),
    ('2', "Part Time"),
    ('3', "Internship"),
)


class Job(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=300)
    location = models.CharField(max_length=300)
    job_type = models.CharField(max_length=1, choices=JOB_TYPE)
    salary = models.CharField(max_length=30)
    expected_experience = models.CharField(max_length=50)
    description = RichTextField()
    last_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Applicant(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    match_score = models.FloatField(default=0)


    def __str__(self):
        return f"{self.user.email} applied for {self.job.title}"



class BookmarkJob(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    bookmarked_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} bookmarked {self.job}"
    

class Resume(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    resume_file = models.FileField(upload_to='resumes/')
    uploaded_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return self.user.email


