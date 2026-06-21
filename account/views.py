from django.contrib import auth, messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse, reverse_lazy

from account.forms import (
    UserLoginForm,
    EmployeeRegistrationForm,
    EmployerRegistrationForm,
    EmployeeProfileEditForm,
)
from account.models import User
from jobapp.permission import user_is_employee


# ---------------- LOGIN REDIRECT ---------------- #

def get_success_url(request):
    if 'next' in request.GET and request.GET['next']:
        return request.GET['next']
    return reverse('jobapp:home')


# ---------------- EMPLOYEE REGISTER ---------------- #

def employee_registration(request):
    form = EmployeeRegistrationForm(request.POST or None)

    if form.is_valid():
        user = form.save(commit=False)
        user.role = 'employee'
        user.save()
        messages.success(request, 'Employee registered successfully.')
        return redirect('account:login')

    return render(request, 'account/employee-registration.html', {
        'form': form
    })


# ---------------- EMPLOYER REGISTER ---------------- #

def employer_registration(request):
    form = EmployerRegistrationForm(request.POST or None)

    if form.is_valid():
        user = form.save(commit=False)
        user.role = 'employer'
        user.save()
        messages.success(request, 'Employer registered successfully.')
        return redirect('account:login')

    return render(request, 'account/employer-registration.html', {
        'form': form
    })


# ---------------- EDIT PROFILE ---------------- #

@login_required(login_url=reverse_lazy('account:login'))
@user_is_employee
def employee_edit_profile(request, id):
    user = get_object_or_404(User, id=id)
    form = EmployeeProfileEditForm(request.POST or None, instance=user)

    if form.is_valid():
        form.save()
        messages.success(request, 'Profile updated successfully.')
        return redirect('account:edit-profile', id=user.id)

    return render(request, 'account/employee-edit-profile.html', {
        'form': form
    })


# ---------------- LOGIN ---------------- #

def user_logIn(request):
    if request.user.is_authenticated:
        return redirect('/')

    form = UserLoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        auth.login(request, form.get_user())
        return HttpResponseRedirect(get_success_url(request))

    return render(request, 'account/login.html', {
        'form': form
    })


# ---------------- LOGOUT ---------------- #

def user_logOut(request):
    auth.logout(request)
    messages.success(request, 'You are successfully logged out.')
    return redirect('account:login')
