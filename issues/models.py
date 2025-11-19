from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MaxLengthValidator


class CustomUser(AbstractUser):
    """Custom user model with user type field"""
    USER_TYPE_CHOICES = [
        ('citizen', 'Citizen'),
        ('authority', 'Authority'),
    ]
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, default='citizen')
    
    def __str__(self):
        return f"{self.username} ({self.get_user_type_display()})"


class Issue(models.Model):
    """Civic issue submitted by citizens"""
    STATUS_CHOICES = [
        ('submitted', 'Submitted'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('rejected', 'Rejected'),
    ]
    
    title = models.CharField(max_length=100, validators=[MaxLengthValidator(100)])
    description = models.TextField()
    location = models.TextField()  # Free text location
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='submitted')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='issues')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.get_status_display()}"


class IssuePhoto(models.Model):
    """Photos attached to an issue"""
    issue = models.ForeignKey(Issue, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='issue_photos/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['uploaded_at']
    
    def __str__(self):
        return f"Photo for {self.issue.title}"


class Comment(models.Model):
    """Comments on issues (can be from citizens or authorities)"""
    issue = models.ForeignKey(Issue, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='comments')
    text = models.TextField()
    is_authority = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"Comment by {self.author.username} on {self.issue.title}"


class StatusHistory(models.Model):
    """Track status changes for issues"""
    STATUS_CHOICES = [
        ('submitted', 'Submitted'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('rejected', 'Rejected'),
    ]
    
    issue = models.ForeignKey(Issue, on_delete=models.CASCADE, related_name='status_history')
    old_status = models.CharField(max_length=20, choices=STATUS_CHOICES, null=True, blank=True)
    new_status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    changed_by = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='status_changes')
    changed_at = models.DateTimeField(auto_now_add=True)
    comment = models.TextField(blank=True, null=True)  # Optional comment when status changes
    
    class Meta:
        ordering = ['changed_at']
        verbose_name_plural = 'Status Histories'
    
    def __str__(self):
        return f"{self.issue.title}: {self.old_status} → {self.new_status}"
