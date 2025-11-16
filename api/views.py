from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .utils import verify_supabase_token
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from api.decorators import require_supabase_auth
from api.models import Profile
from rest_framework.decorators import api_view
from temporalio.client import Client as TemporalClient
from .workflows.create_application_workflow import CreateApplicationWorkflow
from django.views.decorators.http import require_GET
from supabase import create_client, Client
import os
import json
from jetflow.brodcast import broadcast_status


SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

MANDATORY_FIELDS = ["full_name", "username", "contact_number"]  # example
OPTIONAL_FIELDS = ["avatar_url", "bio", "location"]

def calculate_completion(profile: Profile) -> int:
    total_fields = len(MANDATORY_FIELDS + OPTIONAL_FIELDS)
    filled = 0
    for field in MANDATORY_FIELDS + OPTIONAL_FIELDS:
        if getattr(profile, field, None):
            filled += 1
    return int((filled / total_fields) * 100)

class ProfileView(APIView):
    @require_supabase_auth
    def get(self, request):
        user_id = request.user_id  # from decorator
        try:
            profile = Profile.objects.get(id=user_id)
        except Profile.DoesNotExist:
            return Response({"error": "Profile not found"}, status=status.HTTP_404_NOT_FOUND)
        
        data = {field: getattr(profile, field, None) for field in MANDATORY_FIELDS + OPTIONAL_FIELDS}
        data["completion_percent"] = calculate_completion(profile)
        return Response(data, status=status.HTTP_200_OK)

    @require_supabase_auth
    def put(self, request):
        user_id = request.user_id
        try:
            profile = Profile.objects.get(id=user_id)
        except Profile.DoesNotExist:
            return Response({"error": "Profile not found"}, status=status.HTTP_404_NOT_FOUND)
        
        for field in MANDATORY_FIELDS + OPTIONAL_FIELDS:
            if field in request.data:
                setattr(profile, field, request.data[field])
        
        profile.save()
        data = {field: getattr(profile, field, None) for field in MANDATORY_FIELDS + OPTIONAL_FIELDS}
        data["completion_percent"] = calculate_completion(profile)
        return Response(data, status=status.HTTP_200_OK)


@csrf_exempt
@require_supabase_auth
def protected_view(request):
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return JsonResponse({"error": "Missing or invalid Authorization header"}, status=401)

    token = auth_header.split(" ")[1]
    user = verify_supabase_token(token)

    if not user:
        return JsonResponse({"error": "Invalid or expired token"}, status=401)

    return JsonResponse({"message": "Authenticated", "user": user.model_dump()})



# ---------------------------------------------Application Creation View---------------------------------------------
# @api_view(['POST'])
@csrf_exempt
@require_supabase_auth
async def create_application(request):
    if request.method != "POST":
        return JsonResponse({"error": "Only POST allowed"}, status=405)

    data = json.loads(request.body)
    app_name = data.get("name")
    description = data.get("description")
    category = data.get("category")
    client_id = data.get("client_id")

    if not app_name or not client_id:
        return JsonResponse({"error": "app_name and client_id are required"}, status=400)
    
    response = supabase.table("client_applications").insert({
        "name": app_name,
        "client_id": client_id,
        "description": description,
        "category": category,
        "status": "in_progress"
    }).execute()
    app_id = response.data[0]["id"]
    print(f"Inserted application with ID: {app_id}")
    await broadcast_status(app_id, "App creation started")

    # Trigger Temporal workflow
    temporal_client = await TemporalClient.connect("temporal:7233")  # replace with your Temporal address
    workflow_handle = await temporal_client.start_workflow(
        CreateApplicationWorkflow.run,
        args=[app_name, app_id],
        id=f"create_app_{client_id}_{app_name}",
        task_queue="application-creation",
    )

    return JsonResponse({"workflow_id": workflow_handle.id, "message": "Application creation started", "app_id": app_id})

@require_GET
def application_status(request, app_id):
    """
    Return current application status and workflow counts.
    """
    try:
        response = supabase.table("client_applications").select("id,name,status,workflow_count,max_workflows").eq("id", app_id).execute()
        if not response.data or len(response.data) == 0:
            return JsonResponse({"message": "Application not found"}, status=404)
        return JsonResponse(response.data[0])
    except Exception as e:
        return JsonResponse({"message": str(e)}, status=500)