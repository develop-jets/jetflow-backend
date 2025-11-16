from django.urls import path
from .views import protected_view, ProfileView, create_application, application_status

urlpatterns = [
    path("test-auth/", protected_view, name="test_auth"),
    path('profile/', ProfileView.as_view(), name='profile'),
    path("create-application/", create_application, name="create-application"),
    path("applications/<str:app_id>/status/", application_status, name="application-status"),
]