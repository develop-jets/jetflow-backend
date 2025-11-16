import uuid
from django.db import models
from django.utils import timezone

# NOTE:
# - We use UUIDField to match Supabase gen_random_uuid()
# - We don't create FK to Django's auth.User because Supabase auth.users is external.
#   Instead we store user_id as UUIDField to reference Supabase user id.
# - Adjust max_length / nullability as per your existing Supabase schema if needed.

class Organization(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.TextField()                       # Supabase used TEXT
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "organizations"
        ordering = ("created_at",)

    def __str__(self):
        return self.name


class Profile(models.Model):
    # This profile.id references auth.users.id in Supabase (UUID)
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    full_name = models.TextField(blank=True, null=True)
    username = models.TextField(blank=True, null=True, unique=True)
    avatar_url = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "profiles"
        ordering = ("created_at",)

    def __str__(self):
        return self.username or str(self.id)


class Membership(models.Model):
    # composite primary key (user_id, org_id) in Supabase; Django doesn't support composite PK natively,
    # so we make a unique_together constraint and an auto id field.
    id = models.BigAutoField(primary_key=True)
    user_id = models.UUIDField()        # references auth.users(id) in Supabase
    org_id = models.UUIDField()         # references organizations(id)
    role = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "memberships"
        unique_together = (("user_id", "org_id"),)
        ordering = ("created_at",)

    def __str__(self):
        return f"{self.user_id} @ {self.org_id} ({self.role})"


class Invite(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    org_id = models.UUIDField(blank=True, null=True)   # can be null if not linked yet
    email = models.TextField()
    role = models.TextField()
    token = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = "invites"
        ordering = ("created_at",)

    def __str__(self):
        return f"Invite {self.email} -> {self.org_id}"