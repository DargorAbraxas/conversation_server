"""
ASGI config for web_voice project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""

import os

from channels.auth import AuthMiddlewareStack
from channels.routing import ProtocolTypeRouter
from channels.security.websocket import AllowedHostsOriginValidator
from django.core.asgi import get_asgi_application

from questionnaire.consumers import ChatConsumer

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_voice.settings')
django_asgi_app = get_asgi_application()

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": AllowedHostsOriginValidator(
        AuthMiddlewareStack(ChatConsumer.as_asgi())
    )
})

import os
from django.conf import settings
from django.contrib.staticfiles.handlers import ASGIStaticFilesHandler

if settings.DEBUG:
    # Wrap the ASGI application to serve static files in development
    application = ASGIStaticFilesHandler(application)