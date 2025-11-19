from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Issue, IssuePhoto, Comment, StatusHistory, CustomUser
from .forms import (
    CitizenSignupForm, IssueSubmissionForm, CommentForm,
    StatusUpdateForm, ProfileUpdateForm
)
from .decorators import citizen_required, authority_required


def home(request):
    """Landing page"""
    return render(request, 'issues/home.html')


def signup(request):
    """Citizen signup view"""
    if request.user.is_authenticated:
        if request.user.user_type == 'citizen':
            return redirect('issues:my_issues')
        else:
            return redirect('issues:authority_dashboard')
    
    if request.method == 'POST':
        form = CitizenSignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Account created successfully! Please log in.')
            return redirect('issues:login')
    else:
        form = CitizenSignupForm()
    
    return render(request, 'issues/signup.html', {'form': form})


def login_view(request):
    """Login view for both user types"""
    if request.user.is_authenticated:
        if request.user.user_type == 'citizen':
            return redirect('issues:my_issues')
        else:
            return redirect('issues:authority_dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            if user.user_type == 'citizen':
                return redirect('issues:my_issues')
            else:
                return redirect('issues:authority_dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'issues/login.html')


@login_required
def logout_view(request):
    """Logout view"""
    from django.contrib.auth import logout
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('issues:home')


# Citizen Views

@citizen_required
def submit_issue(request):
    """Submit a new issue"""
    if request.method == 'POST':
        form = IssueSubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            # Validate photos manually
            photos = request.FILES.getlist('photos')
            if len(photos) > 3:
                form.add_error('photos', 'You can upload a maximum of 3 photos.')
                return render(request, 'issues/submit_issue.html', {'form': form})
            
            for photo in photos:
                if photo.size > 10 * 1024 * 1024:  # 10MB
                    form.add_error('photos', f'{photo.name} is too large. Maximum size is 10MB.')
                    return render(request, 'issues/submit_issue.html', {'form': form})
                if not photo.content_type.startswith('image/'):
                    form.add_error('photos', f'{photo.name} is not a valid image file.')
                    return render(request, 'issues/submit_issue.html', {'form': form})
            
            issue = form.save(commit=False)
            issue.user = request.user
            issue.status = 'submitted'
            issue.save()
            
            # Handle photo uploads
            for photo in photos[:3]:  # Ensure max 3
                IssuePhoto.objects.create(issue=issue, image=photo)
            
            # Create initial status history
            StatusHistory.objects.create(
                issue=issue,
                old_status=None,
                new_status='submitted',
                changed_by=request.user
            )
            
            messages.success(request, 'Issue submitted successfully!')
            return redirect('issues:issue_detail', issue_id=issue.id)
    else:
        form = IssueSubmissionForm()
    
    return render(request, 'issues/submit_issue.html', {'form': form})


@citizen_required
def my_issues(request):
    """List of user's submitted issues"""
    issues = Issue.objects.filter(user=request.user)
    return render(request, 'issues/my_issues.html', {'issues': issues})


@citizen_required
def issue_detail(request, issue_id):
    """Detail view of an issue (citizen view)"""
    issue = get_object_or_404(Issue, id=issue_id, user=request.user)
    status_history = issue.status_history.all()
    comments = issue.comments.all()
    
    return render(request, 'issues/issue_detail.html', {
        'issue': issue,
        'status_history': status_history,
        'comments': comments,
    })


# Authority Views

@authority_required
def authority_dashboard(request):
    """Authority dashboard with all issues"""
    issues = Issue.objects.all()
    
    # Filter by status if provided
    status_filter = request.GET.get('status', '')
    if status_filter:
        issues = issues.filter(status=status_filter)
    
    return render(request, 'issues/authority/dashboard.html', {
        'issues': issues,
        'current_filter': status_filter,
    })


@authority_required
def authority_issue_detail(request, issue_id):
    """Detail view of an issue (authority view)"""
    issue = get_object_or_404(Issue, id=issue_id)
    status_history = issue.status_history.all()
    comments = issue.comments.all()
    
    # Handle status update
    if request.method == 'POST' and 'update_status' in request.POST:
        status_form = StatusUpdateForm(request.POST, current_status=issue.status)
        if status_form.is_valid():
            old_status = issue.status
            new_status = status_form.cleaned_data['new_status']
            comment_text = status_form.cleaned_data.get('comment', '')
            
            issue.status = new_status
            issue.save()
            
            # Create status history entry
            StatusHistory.objects.create(
                issue=issue,
                old_status=old_status,
                new_status=new_status,
                changed_by=request.user,
                comment=comment_text if comment_text else None
            )
            
            # If comment provided, also create a comment
            if comment_text:
                Comment.objects.create(
                    issue=issue,
                    author=request.user,
                    text=comment_text,
                    is_authority=True
                )
            
            messages.success(request, 'Status updated successfully!')
            return redirect('issues:authority_issue_detail', issue_id=issue.id)
    else:
        status_form = StatusUpdateForm(current_status=issue.status)
    
    # Handle comment submission
    if request.method == 'POST' and 'add_comment' in request.POST:
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.issue = issue
            comment.author = request.user
            comment.is_authority = True
            comment.save()
            messages.success(request, 'Comment added successfully!')
            return redirect('issues:authority_issue_detail', issue_id=issue.id)
    else:
        comment_form = CommentForm()
    
    return render(request, 'issues/authority/issue_detail.html', {
        'issue': issue,
        'status_history': status_history,
        'comments': comments,
        'status_form': status_form,
        'comment_form': comment_form,
    })


@citizen_required
def citizen_settings(request):
    """Citizen settings page"""
    if request.method == 'POST' and 'update_profile' in request.POST:
        profile_form = ProfileUpdateForm(request.POST, instance=request.user)
        if profile_form.is_valid():
            profile_form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('issues:citizen_settings')
    else:
        profile_form = ProfileUpdateForm(instance=request.user)
    
    if request.method == 'POST' and 'change_password' in request.POST:
        from django.contrib.auth.forms import PasswordChangeForm
        password_form = PasswordChangeForm(request.user, request.POST)
        if password_form.is_valid():
            password_form.save()
            messages.success(request, 'Password changed successfully!')
            return redirect('issues:citizen_settings')
    else:
        from django.contrib.auth.forms import PasswordChangeForm
        password_form = PasswordChangeForm(request.user)
    
    return render(request, 'issues/settings.html', {
        'profile_form': profile_form,
        'password_form': password_form,
    })


@authority_required
def authority_settings(request):
    """Authority settings page"""
    if request.method == 'POST' and 'update_profile' in request.POST:
        profile_form = ProfileUpdateForm(request.POST, instance=request.user)
        if profile_form.is_valid():
            profile_form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('issues:authority_settings')
    else:
        profile_form = ProfileUpdateForm(instance=request.user)
    
    if request.method == 'POST' and 'change_password' in request.POST:
        from django.contrib.auth.forms import PasswordChangeForm
        password_form = PasswordChangeForm(request.user, request.POST)
        if password_form.is_valid():
            password_form.save()
            messages.success(request, 'Password changed successfully!')
            return redirect('issues:authority_settings')
    else:
        from django.contrib.auth.forms import PasswordChangeForm
        password_form = PasswordChangeForm(request.user)
    
    return render(request, 'issues/authority/settings.html', {
        'profile_form': profile_form,
        'password_form': password_form,
    })
