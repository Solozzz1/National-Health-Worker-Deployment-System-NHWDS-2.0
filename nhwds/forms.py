from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import (
    HealthWorker, Facility, Vacancy, Posting, 
    Incentive, UserProfile
)
from .utils.constants import PROVINCE_CHOICES
import re


class UserRegistrationForm(UserCreationForm):
    """Form for user registration with role assignment."""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter email address'
        })
    )
    role = forms.ChoiceField(
        choices=UserProfile.ROLE_CHOICES, 
        required=True,
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    province = forms.ChoiceField(
        choices=[('', '---------')] + PROVINCE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    district = forms.CharField(
        max_length=100, 
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter district'
        })
    )
    phone_number = forms.CharField(
        max_length=20, 
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter phone number'
        })
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'first_name', 'last_name']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter username'
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter first name'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter last name'
            }),
            'password1': forms.PasswordInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter password'
            }),
            'password2': forms.PasswordInput(attrs={
                'class': 'form-control',
                'placeholder': 'Confirm password'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add help text for password requirements
        self.fields['password1'].help_text = 'Password must be at least 8 characters long and contain letters and numbers.'
        self.fields['password2'].help_text = 'Enter the same password as before, for verification.'
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("A user with this email already exists.")
        return email
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("A user with this username already exists.")
        return username
    
    def clean_first_name(self):
        val = (self.cleaned_data.get('first_name') or '').strip()
        if val and val.isdigit():
            raise forms.ValidationError("First name cannot be numbers only.")
        return val

    def clean_last_name(self):
        val = (self.cleaned_data.get('last_name') or '').strip()
        if val and val.isdigit():
            raise forms.ValidationError("Last name cannot be numbers only.")
        return val

    def clean_district(self):
        val = (self.cleaned_data.get('district') or '').strip()
        if val and val.isdigit():
            raise forms.ValidationError("District cannot be numbers only.")
        return val

    def clean_phone_number(self):
        val = (self.cleaned_data.get('phone_number') or '').strip()
        if not val:
            return val
        if not re.fullmatch(r"^[+\d][\d \-()]{6,19}$", val):
            raise forms.ValidationError("Enter a valid phone number.")
        return val
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            # Update the automatically created profile instead of creating a new one
            profile, created = UserProfile.objects.get_or_create(
                user=user,
                defaults={'role': 'VIEWER'}
            )
            profile.role = self.cleaned_data['role']
            profile.province = self.cleaned_data.get('province', '')
            profile.district = self.cleaned_data.get('district', '')
            profile.phone_number = self.cleaned_data.get('phone_number', '')
            profile.save()
        return user


class HealthWorkerForm(forms.ModelForm):
    """Form for creating and updating health worker records."""
    province = forms.ChoiceField(
        choices=[('', '---------')] + PROVINCE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    class Meta:
        model = HealthWorker
        fields = [
            'worker_id', 'name', 'qualification', 'specialization',
            'current_facility', 'status', 'province', 'district',
            'hardship_score', 'years_of_experience', 'email', 'phone_number'
        ]
        widgets = {
            'worker_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., HW001'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'qualification': forms.Select(attrs={'class': 'form-control'}),
            'specialization': forms.TextInput(attrs={'class': 'form-control'}),
            'current_facility': forms.Select(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'province': forms.Select(attrs={'class': 'form-control'}),
            'district': forms.TextInput(attrs={'class': 'form-control'}),
            'hardship_score': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'max': '10', 'step': '0.1'}),
            'years_of_experience': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def clean_worker_id(self):
        val = (self.cleaned_data.get('worker_id') or '').strip()
        if not val:
            return val
        if val.isdigit():
            raise forms.ValidationError("Worker ID cannot be numbers only.")
        return val

    def clean_name(self):
        val = (self.cleaned_data.get('name') or '').strip()
        if val and val.isdigit():
            raise forms.ValidationError("Name cannot be numbers only.")
        return val

    def clean_specialization(self):
        val = (self.cleaned_data.get('specialization') or '').strip()
        if val and val.isdigit():
            raise forms.ValidationError("Specialization cannot be numbers only.")
        return val

    def clean_district(self):
        val = (self.cleaned_data.get('district') or '').strip()
        if val and val.isdigit():
            raise forms.ValidationError("District cannot be numbers only.")
        return val

    def clean_phone_number(self):
        val = (self.cleaned_data.get('phone_number') or '').strip()
        if not val:
            return val
        if not re.fullmatch(r"^[+\d][\d \-()]{6,19}$", val):
            raise forms.ValidationError("Enter a valid phone number.")
        return val

    def clean_hardship_score(self):
        val = self.cleaned_data.get('hardship_score')
        if val is not None and (val < 0 or val > 10):
            raise forms.ValidationError("Hardship score must be between 0 and 10.")
        return val

    def clean_years_of_experience(self):
        val = self.cleaned_data.get('years_of_experience')
        if val is not None and val < 0:
            raise forms.ValidationError("Years of experience cannot be negative.")
        return val


class FacilityForm(forms.ModelForm):
    """Form for creating and updating facility records."""
    province = forms.ChoiceField(
        choices=PROVINCE_CHOICES,
        required=True,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    class Meta:
        model = Facility
        fields = [
            'facility_id', 'name', 'facility_type', 'province', 'district',
            'address', 'hardship_index', 'workload_index',
            'total_staff_capacity', 'current_staff_count'
        ]
        widgets = {
            'facility_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., FAC001'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'facility_type': forms.Select(attrs={'class': 'form-control'}),
            'province': forms.Select(attrs={'class': 'form-control'}),
            'district': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'hardship_index': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'max': '10', 'step': '0.1'}),
            'workload_index': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'max': '10', 'step': '0.1'}),
            'total_staff_capacity': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'current_staff_count': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
        }

    def clean_facility_id(self):
        val = (self.cleaned_data.get('facility_id') or '').strip()
        if not val:
            return val
        if val.isdigit():
            raise forms.ValidationError("Facility ID cannot be numbers only.")
        return val

    def clean_name(self):
        val = (self.cleaned_data.get('name') or '').strip()
        if val and val.isdigit():
            raise forms.ValidationError("Name cannot be numbers only.")
        return val

    def clean_district(self):
        val = (self.cleaned_data.get('district') or '').strip()
        if val and val.isdigit():
            raise forms.ValidationError("District cannot be numbers only.")
        return val

    def clean_address(self):
        val = (self.cleaned_data.get('address') or '').strip()
        if val and re.fullmatch(r"\d+", val):
            raise forms.ValidationError("Address cannot be numbers only.")
        return val

    def clean_hardship_index(self):
        val = self.cleaned_data.get('hardship_index')
        if val is not None and (val < 0 or val > 10):
            raise forms.ValidationError("Hardship index must be between 0 and 10.")
        return val

    def clean_workload_index(self):
        val = self.cleaned_data.get('workload_index')
        if val is not None and (val < 0 or val > 10):
            raise forms.ValidationError("Workload index must be between 0 and 10.")
        return val


class VacancyForm(forms.ModelForm):
    """Form for creating and updating vacancy records."""
    
    class Meta:
        model = Vacancy
        fields = [
            'vacancy_id', 'facility', 'position_title',
            'required_qualification', 'required_specialization',
            'status', 'description'
        ]
        widgets = {
            'vacancy_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., VAC001'}),
            'facility': forms.Select(attrs={'class': 'form-control'}),
            'position_title': forms.TextInput(attrs={'class': 'form-control'}),
            'required_qualification': forms.Select(attrs={'class': 'form-control'}),
            'required_specialization': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def clean_vacancy_id(self):
        val = (self.cleaned_data.get('vacancy_id') or '').strip()
        if not val:
            return val
        if val.isdigit():
            raise forms.ValidationError("Vacancy ID cannot be numbers only.")
        return val

    def clean_position_title(self):
        val = (self.cleaned_data.get('position_title') or '').strip()
        if val and val.isdigit():
            raise forms.ValidationError("Position title cannot be numbers only.")
        return val

    def clean_required_specialization(self):
        val = (self.cleaned_data.get('required_specialization') or '').strip()
        if val and val.isdigit():
            raise forms.ValidationError("Specialization cannot be numbers only.")
        return val


class PostingForm(forms.ModelForm):
    """Form for creating posting/transfer requests."""
    
    class Meta:
        model = Posting
        fields = [
            'posting_id', 'worker', 'facility', 'vacancy',
            'expected_start_date', 'notes'
        ]
        widgets = {
            'posting_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., POST001'}),
            'worker': forms.Select(attrs={'class': 'form-control'}),
            'facility': forms.Select(attrs={'class': 'form-control'}),
            'vacancy': forms.Select(attrs={'class': 'form-control'}),
            'expected_start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def clean_posting_id(self):
        val = (self.cleaned_data.get('posting_id') or '').strip()
        if not val:
            return val
        if val.isdigit():
            raise forms.ValidationError("Posting ID cannot be numbers only.")
        return val

    def clean_notes(self):
        val = (self.cleaned_data.get('notes') or '').strip()
        if val and len(val) > 1000:
            raise forms.ValidationError("Notes cannot exceed 1000 characters.")
        return val


class PostingReviewForm(forms.ModelForm):
    """Form for reviewing and approving/rejecting postings."""
    
    class Meta:
        model = Posting
        fields = ['status', 'rejection_reason']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
            'rejection_reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class IncentiveForm(forms.ModelForm):
    """Form for creating and managing incentives."""
    
    class Meta:
        model = Incentive
        fields = [
            'incentive_id', 'worker', 'posting', 'incentive_type',
            'value', 'description', 'date_applied', 'end_date', 'is_active'
        ]
        widgets = {
            'incentive_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., INC001'}),
            'worker': forms.Select(attrs={'class': 'form-control'}),
            'posting': forms.Select(attrs={'class': 'form-control'}),
            'incentive_type': forms.Select(attrs={'class': 'form-control'}),
            'value': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'date_applied': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean_incentive_id(self):
        val = (self.cleaned_data.get('incentive_id') or '').strip()
        if not val:
            return val
        if val.isdigit():
            raise forms.ValidationError("Incentive ID cannot be numbers only.")
        return val

    def clean_description(self):
        val = (self.cleaned_data.get('description') or '').strip()
        if val and val.isdigit():
            raise forms.ValidationError("Description cannot be numbers only.")
        return val

    def clean_value(self):
        val = self.cleaned_data.get('value')
        if val is not None and val < 0:
            raise forms.ValidationError("Value cannot be negative.")
        return val

