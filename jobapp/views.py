from .forms import ResumeUploadForm
from .models import Resume
from jobapp.resume_nlp import ResumeAnalysis
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.http import JsonResponse
from jobapp.models import Job, Applicant, BookmarkJob
from jobapp.forms import JobForm, JobEditForm
from jobapp.permission import user_is_employer, user_is_employee

User = get_user_model()

# ---------------- HOME ---------------- #

def home_view(request):
    jobs = Job.objects.all().order_by('-created_at')[:6]
    total_candidates = User.objects.filter(role='employee').count()
    total_companies = User.objects.filter(role='employer').count()
    total_completed_jobs = Applicant.objects.values('job').distinct().count()

    return render(request, 'jobapp/index.html', {
        'jobs': jobs,
        'total_jobs': jobs.count(),
        'total_candidates': total_candidates,
        'total_completed_jobs': total_completed_jobs,
        'total_companies': total_companies,
    })


# ---------------- ABOUT ---------------- #

def about_view(request):
    return render(request, 'jobapp/about.html')


# ---------------- CONTACT ---------------- #

def contact_view(request):
    return render(request, 'jobapp/contact.html')



# ---------------- JOB LIST ---------------- #

def job_list_view(request):
    jobs = Job.objects.all().order_by('-created_at')
    return render(request, 'jobapp/job-list.html', {
        'page_obj': jobs
    })

# ---------------- CREATE JOB ---------------- #

@login_required(login_url=reverse_lazy('account:login'))
@user_is_employer
def create_job_view(request):
    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.user = request.user
            job.save()
            messages.success(request, 'Job posted successfully!')
            return redirect('jobapp:job-list')
        else:
            print("❌ FORM ERRORS →", form.errors)  # <<< THIS LINE
    else:
        form = JobForm()

    return render(request, 'jobapp/post-job.html', {'form': form})



# ---------------- SINGLE JOB ---------------- #

def single_job_view(request, id):
    job = get_object_or_404(Job, id=id)
    match_score = None
    if request.user.is_authenticated and request.user.role == 'employee':
        try:
            resume = Resume.objects.get(user=request.user)
            ra = ResumeAnalysis()
            resume_text = ra.convertresumefileToText(resume.resume_file.path)
            match_score = ra.score_resume(resume_text, job.description)
        except Resume.DoesNotExist:
            match_score = None

    return render(request, 'jobapp/job-single.html', {
        'job': job,
        'match_score': match_score,
    })


# ---------------- APPLY JOB ---------------- #

@login_required(login_url=reverse_lazy('account:login'))
@user_is_employee
def apply_job_view(request, id):

    job = Job.objects.get(id=id)

    if Applicant.objects.filter(user=request.user, job=job).exists():
        messages.warning(request, "You already applied for this job")
        return redirect('jobapp:single-job', id=id)

    try:
        resume = Resume.objects.get(user=request.user)
    except Resume.DoesNotExist:
        messages.error(request, "Please upload resume first")
        return redirect('jobapp:upload-resume')

    # Calculate match score
    from .resume_nlp import ResumeAnalysis
    ra = ResumeAnalysis()

    resume_text = ra.convertresumefileToText(resume.resume_file.path)

    score = ra.score_resume(resume_text, job.description)

    Applicant.objects.create(
        user=request.user,
        job=job,
        match_score=score
    )

    messages.success(request, "Applied Successfully!")
    return redirect('jobapp:dashboard')

# ---------------- DASHBOARD ---------------- #

@login_required(login_url=reverse_lazy('account:login'))
def dashboard_view(request):
    context = {
        'jobs': [],
        'appliedjobs': [],
        'savedjobs': [],
    }

    if request.user.role == 'employer':
        context['jobs'] = Job.objects.filter(user=request.user)

    elif request.user.role == 'employee':
        context['appliedjobs'] = Applicant.objects.filter(user=request.user)
        context['savedjobs'] = BookmarkJob.objects.filter(user=request.user)

    return render(request, 'jobapp/dashboard.html', context)


# ---------------- DELETE JOB ---------------- #

@login_required(login_url=reverse_lazy('account:login'))
@user_is_employer
def delete_job_view(request, id):
    job = get_object_or_404(Job, id=id, user=request.user)
    job.delete()

    return JsonResponse({'status': 'deleted'})



# ---------------- BOOKMARK ---------------- #

@login_required(login_url=reverse_lazy('account:login'))
@user_is_employee
def job_bookmark_view(request, id):
    job = get_object_or_404(Job, id=id)
    BookmarkJob.objects.get_or_create(user=request.user, job=job)
    messages.success(request, 'Job bookmarked.')
    return redirect('jobapp:single-job', id=id)


@login_required(login_url=reverse_lazy('account:login'))
@user_is_employee
def delete_bookmark_view(request, id):
    bookmark = get_object_or_404(BookmarkJob, id=id, user=request.user)
    bookmark.delete()
    messages.success(request, 'Bookmark removed.')
    return redirect('jobapp:dashboard')


# ---------------- EDIT JOB ---------------- #

@login_required(login_url=reverse_lazy('account:login'))
@user_is_employer
def job_edit_view(request, id):
    job = get_object_or_404(Job, id=id, user=request.user)
    form = JobEditForm(request.POST or None, instance=job)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Job updated successfully.')
        return redirect('jobapp:dashboard')

    return render(request, 'jobapp/job-edit.html', {'form': form})

@login_required
def upload_resume_view(request):
    try:
        resume = Resume.objects.get(user=request.user)
    except Resume.DoesNotExist:
        resume = None

    if request.method == 'POST':
        if resume and 'resume_file' in request.FILES and resume.resume_file:
            resume.resume_file.delete(save=False)
        form = ResumeUploadForm(request.POST, request.FILES, instance=resume)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.user = request.user
            obj.save()
            # Recompute match scores for existing applications after resume update
            resume_text = None
            if obj.resume_file:
                ra = ResumeAnalysis()
                resume_text = ra.convertresumefileToText(obj.resume_file.path)
            if resume_text is not None:
                applications = list(Applicant.objects.filter(user=request.user).select_related('job'))
                for application in applications:
                    application.match_score = ra.score_resume(resume_text, application.job.description)
                if applications:
                    Applicant.objects.bulk_update(applications, ['match_score'])
            if resume:
                messages.success(request, "Resume updated successfully!")
            else:
                messages.success(request, "Resume uploaded successfully!")
            return redirect('jobapp:analyze-resume')
    else:
        form = ResumeUploadForm(instance=resume)

    return render(request, 'jobapp/upload_resume.html', {'form': form, 'resume': resume})

@login_required
def analyze_resume_view(request):

    try:
        resume = Resume.objects.get(user=request.user)
    except Resume.DoesNotExist:
        messages.error(request, "Please upload resume first!")
        return redirect('jobapp:upload-resume')

    ra = ResumeAnalysis()

    resume_text = ra.convertresumefileToText(resume.resume_file.path)

    jobs = Job.objects.all()

    results = []

    for job in jobs:
        score = ra.score_resume(resume_text, job.description)
        results.append({
            'job': job,
            'score': score
        })

    results = sorted(results, key=lambda x: x['score'], reverse=True)

    return render(request, 'jobapp/resume_results.html', {
        'results': results
    })

@login_required
@user_is_employer
def view_applicants(request, id):

    job = get_object_or_404(Job, id=id, user=request.user)

    applicants = list(Applicant.objects.filter(job=job).select_related('user', 'job'))
    resume_by_user = {
        resume.user_id: resume
        for resume in Resume.objects.filter(user__in=[a.user_id for a in applicants]).select_related('user')
    }
    ra = ResumeAnalysis()
    updated = []
    for applicant in applicants:
        applicant.resume = resume_by_user.get(applicant.user_id)
        if applicant.resume and applicant.resume.resume_file:
            resume_text = ra.convertresumefileToText(applicant.resume.resume_file.path)
            applicant.match_score = ra.score_resume(resume_text, applicant.job.description)
            updated.append(applicant)
    if updated:
        Applicant.objects.bulk_update(updated, ['match_score'])

    return render(request, 'jobapp/view_applicants.html', {
        'job': job,
        'applicants': applicants
    })






