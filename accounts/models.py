from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User  # if using Supabase users, we’ll map them later


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=255)
    contact_number = models.CharField(max_length=20, blank=True, null=True)
    designation = models.CharField(max_length=100, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    profile_image = models.URLField(blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    completion_score = models.FloatField(default=0.0)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.full_name or str(self.user.email)

    def calculate_completion_score(self):
        """Calculates profile completeness percentage"""
        fields = [
            self.full_name, self.contact_number, self.designation,
            self.address, self.city, self.country, self.profile_image, self.bio
        ]
        filled = sum(1 for f in fields if f)
        return round((filled / len(fields)) * 100, 2)


class OrganizationProfile(models.Model):
    org_id = models.UUIDField(primary_key=True)
    name = models.CharField(max_length=255)
    contact_email = models.EmailField()
    contact_number = models.CharField(max_length=20, blank=True, null=True)
    website = models.URLField(blank=True, null=True)
    industry = models.CharField(max_length=100, blank=True, null=True)
    size = models.CharField(max_length=50, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    logo = models.URLField(blank=True, null=True)
    completion_score = models.FloatField(default=0.0)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    def calculate_completion_score(self):
        fields = [
            self.name, self.contact_email, self.contact_number,
            self.website, self.industry, self.size,
            self.address, self.country, self.logo
        ]
        filled = sum(1 for f in fields if f)
        return round((filled / len(fields)) * 100, 2)