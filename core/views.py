from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import AuthenticationForm  # Import the login form
from django.db import transaction
from django.contrib.auth.decorators import login_required

# Import all models and forms at the top
from .models import Profile, Donation
from .forms import UserForm, ProfileForm, DonationForm, AssignVolunteerForm

# --- Homepage, Login, and Registration View (All-in-one) ---

@transaction.atomic # Ensures both forms save or neither does
def home(request):
    
    # --- THIS IS THE REDIRECT YOU ASKED TO REMOVE ---
    # If user is already logged in, redirect them to the dashboard
    # if request.user.is_authenticated:
    #     return redirect('dashboard')
    # --- TO REMOVE IT: Delete or comment out the 2 lines above ---
    

    # If this is a POST request, it's either a Login or a Registration
    if request.method == 'POST':
        
        # Check which form was submitted (based on the button name)
        if 'login_submit' in request.POST:
            login_form = AuthenticationForm(request, data=request.POST)
            if login_form.is_valid():
                user = login_form.get_user()
                login(request, user)
                return redirect('dashboard')
            else:
                # If login failed, create fresh registration forms
                reg_user_form = UserForm()
                reg_profile_form = ProfileForm()

        elif 'register_submit' in request.POST:
            reg_user_form = UserForm(request.POST)
            reg_profile_form = ProfileForm(request.POST)
            if reg_user_form.is_valid() and reg_profile_form.is_valid():
                user = reg_user_form.save(commit=False)
                user.set_password(reg_user_form.cleaned_data['password'])
                user.save()
                
                profile = reg_profile_form.save(commit=False)
                profile.user = user
                profile.save()
                
                login(request, user)
                return redirect('dashboard')
            else:
                # If registration failed, create a fresh login form
                login_form = AuthenticationForm()
    
    # If this is a GET request (or forms failed), create fresh forms
    else:
        login_form = AuthenticationForm()
        reg_user_form = UserForm()
        reg_profile_form = ProfileForm()

    # Pass all forms to the template
    return render(request, 'core/home.html', {
        'login_form': login_form,
        'reg_user_form': reg_user_form,
        'reg_profile_form': reg_profile_form
    })


# --- Dashboard View (with a fix for Superusers) ---

@login_required
def dashboard(request):
    
    # This try/except block handles users without profiles (like the admin)
    try:
        user_type = request.user.profile.user_type
    except Profile.DoesNotExist:
        # If user is a superuser, send them to the admin site
        if request.user.is_superuser:
            return redirect('/admin/')
        # Otherwise, (e.g., bug) send them home
        else:
            return redirect('home')

    if user_type == 'DONOR':
        donations = Donation.objects.filter(donor=request.user.profile)
        template = 'core/dashboard_donor.html'
        context = {'donations': donations}

    elif user_type == 'NGO':
        pending_donations = Donation.objects.filter(status='PENDING')
        accepted_donations = Donation.objects.filter(accepted_by_ngo=request.user.profile)
        template = 'core/dashboard_ngo.html'
        context = {
            'pending_donations': pending_donations,
            'accepted_donations': accepted_donations
        }

    elif user_type == 'VOLUNTEER':
        available_pickups = Donation.objects.filter(status='ACCEPTED', assigned_to_volunteer=None)
        assigned_pickups = Donation.objects.filter(assigned_to_volunteer=request.user.profile)
        template = 'core/dashboard_volunteer.html'
        context = {
            'available_pickups': available_pickups,
            'assigned_pickups': assigned_pickups
        }
    
    else:
        return redirect('home') # Fallback

    return render(request, template, context)


# --- Donation Workflow Views (These stay the same) ---

@login_required
def add_donation(request):
    if request.user.profile.user_type != 'DONOR':
        return redirect('dashboard')
    if request.method == 'POST':
        form = DonationForm(request.POST)
        if form.is_valid():
            donation = form.save(commit=False)
            donation.donor = request.user.profile
            donation.save()
            return redirect('dashboard')
    else:
        form = DonationForm()
    return render(request, 'core/add_donation.html', {'form': form})

@login_required
def accept_donation(request, donation_id):
    if request.user.profile.user_type != 'NGO':
        return redirect('dashboard')
    donation = get_object_or_404(Donation, id=donation_id)
    if donation.status == 'PENDING':
        donation.status = 'ACCEPTED'
        donation.accepted_by_ngo = request.user.profile
        donation.save()
    return redirect('dashboard')

@login_required
def assign_volunteer(request, donation_id):
    if request.user.profile.user_type != 'NGO':
        return redirect('dashboard')
    donation = get_object_or_404(Donation, id=donation_id)
    if donation.accepted_by_ngo != request.user.profile:
        return redirect('dashboard')
    if request.method == 'POST':
        form = AssignVolunteerForm(request.POST, instance=donation)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = AssignVolunteerForm(instance=donation)
    return render(request, 'core/assign_volunteer.html', {
        'form': form,
        'donation': donation
    })

@login_required
def mark_collected(request, donation_id):
    donation = get_object_or_404(Donation, id=donation_id, assigned_to_volunteer=request.user.profile)
    donation.status = 'COLLECTED'
    donation.save()
    return redirect('dashboard')

@login_required
def mark_delivered(request, donation_id):
    donation = get_object_or_404(Donation, id=donation_id, assigned_to_volunteer=request.user.profile)
    donation.status = 'DELIVERED'
    donation.save()
    return redirect('dashboard')