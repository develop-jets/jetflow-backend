from temporalio import workflow
import asyncio
with workflow.unsafe.imports_passed_through():
    from .activities import create_temp_db_entry, create_flask_app_structure, build_docker_image, update_app_status

@workflow.defn
class CreateApplicationWorkflow:
    @workflow.run
    async def run(self, app_name: str, app_id: str = "") -> str:
        # 1. Create temp DB entry

        app_id = await workflow.execute_activity(
            create_temp_db_entry,
            args=[app_name, app_id],
            start_to_close_timeout=workflow.timedelta(seconds=30)
        )

        # 2. Generate Flask app structure
        await workflow.execute_activity(
            create_flask_app_structure,
            args=[app_id],
            start_to_close_timeout=workflow.timedelta(seconds=60)
        )

        # 3. Build Docker image
        image_name = f"client_app_{app_id}"
        rc = await workflow.execute_activity(
            build_docker_image,
            args=[f"/tmp/app_{app_id}", image_name, app_id],
            start_to_close_timeout=workflow.timedelta(seconds=120)
        )

        # 4. Update DB status
        if rc == 0:
            status = "completed"
        else:
            status = "failed"
        await workflow.execute_activity(
            update_app_status,
            args=[app_id, status],
            start_to_close_timeout=workflow.timedelta(seconds=10)
        )

        return app_id