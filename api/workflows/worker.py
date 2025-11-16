import asyncio
import os
import django
from temporalio.client import Client
from temporalio.worker import Worker
from .create_application_workflow import CreateApplicationWorkflow
from .activities import create_temp_db_entry, create_flask_app_structure, build_docker_image, update_app_status

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "jetflow.settings")
django.setup()


async def main():
    # Connect to Temporal server
    client = await Client.connect("temporal:7233")  # adjust host if needed

    # Start a worker that listens to the "application-task-queue"
    worker = Worker(
        client,
        task_queue="application-creation",
        workflows=[CreateApplicationWorkflow],
        activities=[
            create_temp_db_entry,
            create_flask_app_structure,
            build_docker_image,
            update_app_status,
        ],
    )

    await worker.run()

if __name__ == "__main__":
    asyncio.run(main())