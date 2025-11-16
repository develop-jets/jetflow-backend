from django.contrib import admin
from .models import Organization, Profile, Membership, Invite

admin.site.register(Organization)
admin.site.register(Profile)
admin.site.register(Membership)
admin.site.register(Invite)