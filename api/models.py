# api/models.py
from django.db import models

class Profile(models.Model):
    id = models.UUIDField(primary_key=True)  # FK to auth.users
    full_name = models.TextField(null=True, blank=True)
    username = models.TextField(unique=True, null=True, blank=True)
    avatar_url = models.TextField(null=True, blank=True)
    
    # New fields
    contact_number = models.TextField(null=True, blank=True)
    organization_name = models.TextField(null=True, blank=True)
    organization_role = models.TextField(null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    country = models.TextField(null=True, blank=True)
    profile_image_url = models.TextField(null=True, blank=True)
    about = models.TextField(null=True, blank=True)
    is_org_admin = models.BooleanField(default=False)
    completion_percent = models.IntegerField(default=0)
    updated_at = models.DateTimeField(null=True, blank=True)
    org_domain = models.TextField(null=True, blank=True)
    title = models.TextField(null=True, blank=True)
    bio = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'profiles'
        managed = False  # Important: Django won't create migrations for this table