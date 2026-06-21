from django import forms
from jobapp.models import Job, Applicant, BookmarkJob, Resume


class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = [
            "title",
            "location",
            "job_type",
            "salary",
            "expected_experience",
            "description",
            "last_date",
        ]
        widgets = {
            "last_date": forms.DateInput(attrs={"type": "date"}),
        }


class JobApplyForm(forms.ModelForm):
    class Meta:
        model = Applicant
        fields = ["job"]


class JobBookmarkForm(forms.ModelForm):
    class Meta:
        model = BookmarkJob
        fields = ["job"]


class JobEditForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = [
            "title",
            "location",
            "job_type",
            "salary",
            "expected_experience",
            "description",
            "last_date",
        ]
        widgets = {
            "last_date": forms.DateInput(attrs={"type": "date"}),
        }


# NEW FORM
class ResumeUploadForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = ['resume_file']
