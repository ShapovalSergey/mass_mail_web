import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.layers import get_channel_layer
class Notify(AsyncWebsocketConsumer):
    channel_name="notifications"
    async def connect(self):
        self.roomGroupName = self.scope['user'].username
        print(self.roomGroupName)
        await self.channel_layer.group_add(
            self.roomGroupName ,
            self.channel_name
        )
        await self.accept()
    async def disconnect(self , close_code):
        await self.channel.name.group_discard(
            self.roomGroupName , 
            self.channel_name 
        )
    def _get_connection_id(self):
        return ''.join(e for e in self.channel_name if e.isalnum())
    def send_to_connection(self, connection_id, data):
        return get_channel_layer().group_send(
        self.scope['user'].username, 
        {"type": "send.message", "data": data}
    )
    async def send_message(self, event):
        await self.send(text_data=json.dumps({
                'type': 'send.message',
                'data': event['data']
            }))
      