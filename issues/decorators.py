from functools import wraps
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required


def citizen_required(view_func):
    """Decorator to ensure user is a citizen"""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.user_type != 'citizen':
            return redirect('issues:authority_dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


def authority_required(view_func):
    """Decorator to ensure user is an authority"""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.user_type != 'authority':
            return redirect('issues:my_issues')
        return view_func(request, *args, **kwargs)
    return wrapper

