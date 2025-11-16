import os
from supabase import create_client, Client
from temporalio import activity
from jetflow.brodcast import broadcast_status

# Supabase client
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_KEY")
if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set in env for activities")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


async def push_event(application_id: str, event_type: str, message: str = "", payload: dict | None = None, level: str = "info"):
    payload = payload or {}
    try:
        supabase.table("app_events").insert({
            "application_id": application_id,
            "type": event_type,
            "level": level,
            "message": message,
            "payload": payload
        }).execute()
    except Exception as e:
        # avoid failing workflow because of telemetry; log locally
        print("Failed to push event to supabase:", e)

@activity.defn
async def create_temp_db_entry(app_name: str, app_id: str = "") -> str:
    await push_event(app_id, "create_db_entry", f"Created application record: {app_name}", {"name": app_name})
    await broadcast_status(app_id, f"Database entry created for {app_name}")
    return app_id


@activity.defn
async def create_flask_app_structure(app_id: str):
    base_path = f"/tmp/app_{app_id}"
    os.makedirs(base_path, exist_ok=True)
    # create required folders
    os.makedirs(os.path.join(base_path, "workflows"), exist_ok=True)
    os.makedirs(os.path.join(base_path, "activities"), exist_ok=True)
    # create placeholder files
    with open(os.path.join(base_path, "app.py"), "w") as f:
        f.write("from flask import Flask\napp = Flask(__name__)\n\n@app.route('/')\ndef index():\n    return 'Hello from client app!'")

@activity.defn
async def build_docker_image(app_path: str, image_name: str, application_id: str = None):
    await push_event(application_id, "build_started", f"Build started for image {image_name}")
    # you can stream logs by chunk
    rc = os.system(f"docker build -t {image_name} {app_path} 2>&1 | tee /tmp/build_{image_name}.log")
    if rc == 0:
        supabase.table("client_applications").update({"docker_image": image_name}).eq("id", application_id).execute()
        await push_event(application_id, "build_finished", f"Build finished: {image_name}", {"image": image_name})
        await broadcast_status(application_id, f"Docker build finished: {image_name}")
    else:
        await push_event(application_id, "build_failed", f"Build failed for {image_name}", {"rc": rc})
        await broadcast_status(application_id, f"Docker build failed: {image_name}")
    return rc



@activity.defn
async def update_app_status(app_id: str, status: str):
    supabase.table("client_applications").update({"status": status}).eq("id", app_id).execute()
    await broadcast_status(app_id, f"Status updated: {status}")