from channels.layers import get_channel_layer

async def broadcast_status(app_id: str, message: str):
    channel_layer = get_channel_layer()
    if channel_layer:
        await channel_layer.group_send(
            app_id,
            {
                "app_id": app_id,
                "type": "broadcast",
                "message": message
            }
        )
