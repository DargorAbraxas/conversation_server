from django.urls import path
from django.contrib import admin
from . import views
from . import consumers

app_name = "questionnaire"
urlpatterns = [
    path('admin/', admin.site.urls),
    path("", views.index, name = "index"),
    path("consent/", views.consent, name = "consent"),
    path("participant/", views.participant, name = "participant"),

    ## Routes from first experiment - Commented for second experiment
    # path("options/", views.options, name = "options"),
    # path("conversation/<str:speaker>/", views.conversation, name = "conversation"),
    # path("conversation_stream/<str:speaker>/", views.conversation_stream, name = "conversation_stream"),
    # path("questionnaire/", views.questionnaire, name = "questionnaire"), # First experiment questionnaire

    # Quotes part routes
    path("quotes_explanation/", views.quotes_explanation, name = "quotes_explanation"),
    path("quotes/<int:question_id>", views.quotes, name = "quotes"),

    # Free conversation
    path("conversation_explanation/", views.conversation_explanation, name = "conversation_explanation"),
    path("conversation_jobs/", views.conversation_jobs, name = "conversation_jobs"),
    path("ab_questionnaire/", views.ab_questionnaire, name = "ab_questionnaire"),
    path("start_experiment/", views.start_experiment, name = "start_experiment"),
    path("advance_phase/", views.advance_phase, name = "advance_phase"),
    path("ws/test", consumers.ChatConsumer.as_asgi(), name="testing"),

    path("done/", views.done, name = "done"),
    path("appendix/", views.appendix, name = "appendix")
]

from django.conf import settings
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )

    urlpatterns += static(
        settings.STATIC_URL,
        document_root=settings.STATIC_ROOT
    )