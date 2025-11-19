from django import forms
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from .models import CustomUser, Issue, IssuePhoto, Comment, StatusHistory


class CitizenSignupForm(UserCreationForm):
    """Form for citizen registration"""
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True, label='Name')
    
    class Meta:
        model = CustomUser
        fields = ('username', 'first_name', 'email', 'password1', 'password2')
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.user_type = 'citizen'
        if commit:
            user.save()
        return user


class IssueSubmissionForm(forms.ModelForm):
    """Form for submitting a new issue"""
    photos = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={'accept': 'image/*'}),
        help_text='Upload up to 3 photos (max 10MB each)'
    )
    
    class Meta:
        model = Issue
        fields = ['title', 'description', 'location']
        widgets = {
            'title': forms.TextInput(attrs={'maxlength': 100}),
            'description': forms.Textarea(attrs={'rows': 5}),
            'location': forms.Textarea(attrs={'rows': 3}),
        }


class CommentForm(forms.ModelForm):
    """Form for adding comments"""
    class Meta:
        model = Comment
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={'rows': 3}),
        }


class StatusUpdateForm(forms.Form):
    """Form for updating issue status"""
    STATUS_CHOICES = [
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('rejected', 'Rejected'),
    ]
    
    new_status = forms.ChoiceField(choices=STATUS_CHOICES)
    comment = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3}),
        required=False,
        help_text='Comment is required when changing to In Progress or Rejected'
    )
    
    def __init__(self, *args, **kwargs):
        current_status = kwargs.pop('current_status', None)
        super().__init__(*args, **kwargs)
        
        # Filter choices based on current status
        if current_status == 'submitted':
            self.fields['new_status'].choices = [
                ('in_progress', 'In Progress'),
                ('rejected', 'Rejected'),
            ]
        elif current_status == 'in_progress':
            self.fields['new_status'].choices = [
                ('resolved', 'Resolved'),
            ]
        elif current_status in ['resolved', 'rejected']:
            # No further changes allowed
            self.fields['new_status'].widget = forms.HiddenInput()
    
    def clean(self):
        cleaned_data = super().clean()
        new_status = cleaned_data.get('new_status')
        comment = cleaned_data.get('comment', '').strip()
        
        # Require comment for In Progress or Rejected
        if new_status in ['in_progress', 'rejected'] and not comment:
            raise forms.ValidationError({
                'comment': 'A comment is required when changing status to In Progress or Rejected.'
            })
        
        return cleaned_data


class ProfileUpdateForm(forms.ModelForm):
    """Form for updating user profile"""
    class Meta:
        model = CustomUser
        fields = ['first_name', 'email']
        labels = {
            'first_name': 'Name',
        }

