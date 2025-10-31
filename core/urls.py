from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    # Homepage (which now includes Login and Register)
    path('', views.home, name='home'),  
    
    # Logout URL (sends user back to the homepage)
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    
    # Dashboard URL
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Donation Workflow URLs
    path('donation/add/', views.add_donation, name='add_donation'),
    
    # This line is now fixed (name='accept_donation')
    path('donation/accept/<int:donation_id>/', views.accept_donation, name='accept_donation'),
    
    path('donation/collect/<int:donation_id>/', views.mark_collected, name='mark_collected'),
    path('donation/deliver/<int:donation_id>/', views.mark_delivered, name='mark_delivered'),
    path('donation/assign/<int:donation_id>/', views.assign_volunteer, name='assign_volunteer'),
]