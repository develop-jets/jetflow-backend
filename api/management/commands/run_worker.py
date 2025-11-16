# manage.py command: run_worker.py
from temporalio.client import Client
from temporalio.worker import Worker
from workflows.create_application_workflow import CreateApplicationWorkflow
from workflows.activities import create_temp_db_entry, generate_flask_app, build_docker_image, push_code, update_status

async def start_worker():
    client = await Client.connect("temporal:7233")
    worker = Worker(
        client,
        task_queue="app-creation",
        workflows=[CreateApplicationWorkflow],
        activities=[create_temp_db_entry, generate_flask_app, build_docker_image, push_code, update_status]
    )
    await worker.run()