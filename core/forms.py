from django import forms
from django.contrib.auth.models import User
from .models import Profile, Donation  # Make sure to import Donation

# --- User Registration Forms ---

class UserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password']

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['user_type', 'organization_name', 'phone_number', 'address']

# --- Donation Form (for Donors) ---

class DonationForm(forms.ModelForm):
    class Meta:
        model = Donation
        fields = ['food_type', 'quantity', 'pickup_time', 'pickup_address']
        widgets = {
            'pickup_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

# --- Volunteer Assignment Form (for NGOs) ---

class AssignVolunteerForm(forms.ModelForm):
    # This field creates a dropdown.
    # It queries the Profile model and only shows users who are 'VOLUNTEER's.
    assigned_to_volunteer = forms.ModelChoiceField(
        queryset=Profile.objects.filter(user_type='VOLUNTEER'),
        label="Assign to Volunteer"
    )

    class Meta:
        model = Donation
        fields = ['assigned_to_volunteer'] # Removed the extra period from here