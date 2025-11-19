from django.urls import path
from . import views

app_name = 'issues'

urlpatterns = [
    # Public
    path('', views.home, name='home'),
    path('signup/', views.signup, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Citizen routes
    path('submit/', views.submit_issue, name='submit_issue'),
    path('my-issues/', views.my_issues, name='my_issues'),
    path('my-issues/<int:issue_id>/', views.issue_detail, name='issue_detail'),
    path('settings/', views.citizen_settings, name='citizen_settings'),
    
    # Authority routes
    path('authority/dashboard/', views.authority_dashboard, name='authority_dashboard'),
    path('authority/issues/<int:issue_id>/', views.authority_issue_detail, name='authority_issue_detail'),
    path('authority/settings/', views.authority_settings, name='authority_settings'),
]
