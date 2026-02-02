from django.urls import path , include
from application.consumers import Notify

# Here, "" is routing to the URL ChatConsumer which 
# will handle the chat functionality.
websocket_urlpatterns = [
    path("" , Notify.as_asgi()) , 
] 