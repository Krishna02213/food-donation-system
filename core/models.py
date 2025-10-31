from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    USER_TYPE_CHOICES = (
        ('DONOR', 'Donor'),
        ('NGO', 'NGO'),
        ('VOLUNTEER', 'Volunteer'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES)
    organization_name = models.CharField(max_length=100, blank=True, null=True, help_text="If you are an NGO or Restaurant")
    phone_number = models.CharField(max_length=15)
    address = models.TextField()

    def __str__(self):
        return f"{self.user.username} - {self.get_user_type_display()}"

class Donation(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('ACCEPTED', 'Accepted'),
        ('COLLECTED', 'Collected'),
        ('DELIVERED', 'Delivered'),
    )

    # Who is donating?
    donor = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='donations')

    # Food details
    food_type = models.CharField(max_length=100, help_text="e.g., Cooked Meals, Vegetables, Grains")
    quantity = models.CharField(max_length=50, help_text="e.g., 10 plates, 5 kg")
    pickup_time = models.DateTimeField()
    pickup_address = models.TextField()

    # Tracking details
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    accepted_by_ngo = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True, blank=True, related_name='accepted_donations')
    assigned_to_volunteer = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_pickups')

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.food_type} from {self.donor.organization_name or self.donor.user.username}"
