import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import ChatMessage, Quiz


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.quiz_id = self.scope['url_route']['kwargs']['quiz_id']
        self.room_group_name = f'chat_quiz_{self.quiz_id}'

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

        # Eski mesajları gönder
        messages = await self.get_old_messages()
        for msg in messages:
            await self.send(text_data=json.dumps({
                'message': msg['message'],
                'username': msg['user__username'],
                'is_old': True,
            }))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)
        message = data['message']
        user = self.scope['user']

        # Mesajı veritabanına kaydet
        await self.save_message(user, message)

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message,
                'username': user.username,
            }
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'message': event['message'],
            'username': event['username'],
        }))

    @database_sync_to_async
    def save_message(self, user, message):
        quiz = Quiz.objects.get(id=self.quiz_id)
        ChatMessage.objects.create(quiz=quiz, user=user, message=message)

    @database_sync_to_async
    def get_old_messages(self):
        return list(ChatMessage.objects.filter(
            quiz_id=self.quiz_id
        ).values('message', 'user__username').order_by('date')[:50])