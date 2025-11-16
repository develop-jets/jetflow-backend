from channels.generic.websocket import AsyncWebsocketConsumer
import json

class AppConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        """
        Called when the websocket is handshaking as part of initial connection.
        """
        await self.accept()
        await self.send(text_data=json.dumps({
            'message': 'You are connected!'
        }))

    async def disconnect(self, close_code):
        """
        Called when the WebSocket closes.
        Leave the room if subscribed.
        """
        app_id = getattr(self, "app_id", None)
        if app_id:
            await self.channel_layer.group_discard(app_id, self.channel_name)

    async def receive(self, text_data):
        """
        Called when a message is received from the client.
        Expects JSON with a `type` field to indicate action.
        """
        data = json.loads(text_data)
        msg_type = data.get("type")

        if msg_type == "subscribe":
            await self.subscribe(data)
        elif msg_type == "broadcast":
            await self.broadcast(data)
        else:
            await self.send(text_data=json.dumps({
                "error": "Unknown message type"
            }))

    async def subscribe(self, data):
        """
        Subscribe the client to a room based on app_id
        """
        self.app_id = data.get("app_id")
        if self.app_id:
            await self.channel_layer.group_add(self.app_id, self.channel_name)
            await self.send(text_data=json.dumps({
                "status": "ok",
                "message": f"Subscribed to app {self.app_id}"
            }))
        else:
            await self.send(text_data=json.dumps({
                "status": "error",
                "message": "app_id missing"
            }))

    async def broadcast(self, data):
        """
        Broadcast a message to the room
        """
        app_id = data.get("app_id")
        message = data.get("message")
        if app_id and message:
            await self.channel_layer.group_send(
                app_id,
                {
                    "app_id": app_id,
                    "type": "app_message",
                    "message": message
                }
            )
        else:
            await self.send(text_data=json.dumps({
                "status": "error",
                "message": "app_id or message missing"
            }))

    async def app_message(self, event):
        """
        Receive message from room group
        """
        message = event["message"]
        await self.send(text_data=json.dumps({
            "app_id": event["app_id"],
            "type": "status_update",
            "message": message
        }))