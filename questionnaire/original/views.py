from datetime import timedelta
from django.conf import settings
from django.http import HttpResponseRedirect, JsonResponse
from django.shortcuts import redirect, render, get_object_or_404
from django.utils import timezone
from django.urls import reverse
from .forms import ConsentForm, ParticipantForm, SpeakerForm, QuestionnaireForm
from .models import Answer, Question, User, QuoteAnswer, QuoteQuestion, ABQuestion, ABAnswer, ABComparison
from .response_generation.response_generation import set_speaker_topic
from .services_call import load_llm_model
import random
from asgiref.sync import sync_to_async

# Create your views here.
def index(request):
    return render(request, 'questionnaire/index.html')

def consent(request):
    if request.method == "POST":
        form = ConsentForm(request.POST)
        if form.is_valid():
            return HttpResponseRedirect(reverse("questionnaire:participant"))
    else:
        form = ConsentForm(initial={
            "consent": False
        })

    context = {
        "form": form,
        "title": "Consent form"
    }

    return render(request, "questionnaire/consent.html", context)


def participant(request):
    if request.method == "POST":
        form = ParticipantForm(request.POST)
        if form.is_valid():
            if request.session.get("user_key"):
                user = User.objects.get(id=int(request.session["user_key"]))
            else:
                user = User()
            user.age = form.cleaned_data["age"]
            user.country = form.cleaned_data["country"]
            user.gender = form.cleaned_data["gender"]
            user.education = form.cleaned_data["education"]
            user.familiarity_character = int(form.cleaned_data["familiarity_character"])
            user.familiarity_company = int(form.cleaned_data["familiarity_company"])

            user.save()
            request.session["user_key"] = user.id
            # return HttpResponseRedirect(reverse("questionnaire:options"))  ## No longer to choose talking figure
            return HttpResponseRedirect(reverse("questionnaire:quotes_explanation"))
    else:
        if request.session.get("user_key"):
            user = User.objects.get(id=request.session.get("user_key"))
            form = ParticipantForm(initial={
                "age": user.age,
                "gender": user.gender,
                "education": user.education,
                "country": user.country,
                "familiarity_character": user.familiarity_character,
                "familiarity_company": user.familiarity_company
            })
        else:
            form = ParticipantForm()
    
    context = {
        "form": form,
        "title": "Some info about you"
    }

    return render(request, "questionnaire/participant.html", context)

### Routes from first experiment - Commented for second experiment ###

# def options(request):
#     user = User.objects.get(id=request.session["user_key"])
#     preferred = user.answer_set.filter(question__id=1).first().answer if user.answer_set.filter(question__id=1).first() else None

#     least = user.answer_set.filter(question__id=2).first().answer if user.answer_set.filter(question__id=2).first() else None
#     neutral = user.answer_set.filter(question__id=3).first().answer if user.answer_set.filter(question__id=3).first() else None

#     previous_answers = [preferred, least, neutral]
#     form = SpeakerForm(previous_answers)

#     title_option = "choose_preferred"
#     if preferred and least:
#         title_option = "choose_remaining"
#     elif preferred:
#         title_option = "choose_least"

#     if request.method == "POST":
#         form = SpeakerForm(previous_answers, request.POST)
#         if form.is_valid():
#             if not preferred:
#                 answer = Answer(user=user, question=Question.objects.get(id=1), answer=form.cleaned_data["speaker"])
#                 answer.save()
#             elif not least:
#                 answer = Answer(user=user, question=Question.objects.get(id=2), answer=form.cleaned_data["speaker"])
#                 answer.save()
#             elif not neutral:
#                 answer = Answer(user=user, question=Question.objects.get(id=3), answer=form.cleaned_data["speaker"])
#                 answer.save()
#             context = {
#                 "speaker": form.cleaned_data["speaker"].capitalize()
#             }
#             return redirect("questionnaire:conversation", speaker=answer.answer)
            
#     if preferred and least and neutral:
#         return HttpResponseRedirect(reverse("questionnaire:questionnaire"))
    
#     context = {
#         "form": form,
#         "title": "Select speaker",
#         "title_option": title_option
#     }

#     return render(request, "questionnaire/options.html", context)

# def conversation(request, speaker):
#     context = {
#         "speaker": speaker.capitalize(),
#         "topic": set_speaker_topic(speaker)
#     }

#     return render(request, "questionnaire/conversation.html", context)

# def conversation_stream(request, speaker):
#     context = {
#         "speaker": speaker.capitalize(),
#         "topic": "Talk with Donald Trump about economy"# set_speaker_topic(speaker)
#     }
#     return render(request, "questionnaire/conversation_stream.html", context)

# def questionnaire(request):
#     if request.method == "POST":
#         form = QuestionnaireForm(request.POST)
#         return HttpResponseRedirect(reverse("questionnaire:place"))

#     else:
#         form = QuestionnaireForm()
        
#     context = {
#         "form": form,
#         "title": "Questionnaire"
#     }

#     return render(request, "questionnaire/questionnaire.html", context)


####

# Quotes part routes
def quotes_explanation(request):
    return render(request, "questionnaire/quotes_explanation.html")

def quotes(request, question_id):
    user = User.objects.get(id=request.session["user_key"])
    question = get_object_or_404(QuoteQuestion, id=question_id)
    options = list(question.options.all())
    random.shuffle(options)

    if request.method == "POST":
        ranking = {
            request.POST[f"rank_{option.model_source}"]: option.model_source
            for option in question.options.all()
        }

        QuoteAnswer.objects.update_or_create(
            user=user,
            question=question,
            defaults={
                "ranking": {
                    "ranking": ranking
                }
            }
        )

        # go to next question
        next_question = (
            QuoteQuestion.objects
            .filter(id__gt=question.id)
            .order_by("id")
            .first()
        )

        if next_question:
            return redirect("questionnaire:quotes", question_id=next_question.id)
        else:
            return HttpResponseRedirect(reverse("questionnaire:conversation_explanation"))

    context = {
        "question": question,
        "options": options
    }

    return render(request, "questionnaire/quotes.html", context)

# Coinversation part routes
def conversation_explanation(request):
    return render(request, "questionnaire/conversation_explanation.html")

#### Model assignment
def init_or_get_model_order(request):
    if "model_order" not in request.session:
        user = User.objects.get(id=request.session["user_key"])
        order = [key for key in settings.MODEL_OPTIONS.keys()]
        random.shuffle(order)

        request.session["model_order"] = order
        request.session["model_index"] = 0
        request.session["phase_state"] = "model"

        ## Create here ABComparison key here
        comparison = ABComparison.objects.create(
            user=user,
            label_a=order[0],
            label_b=order[1]
        )
        
        request.session["ab_comparison_id"] = comparison.id

    return (
        request.session["model_order"],
        request.session["model_index"],
        request.session["phase_state"]
    )

async def conversation_jobs(request):
    model_order, model_index, phase_state = await sync_to_async(
        init_or_get_model_order,
        thread_sensitive=True
    )(request)

    if phase_state == "done":
        return redirect("questionnaire:ab_questionnaire")

    if phase_state == "washout":
        return render(request, "questionnaire/washout.html")

    current_model_key = model_order[model_index]
    await load_llm_model(settings.MODEL_OPTIONS[current_model_key])

    if model_index == 0:
        context = {
            "speaker": "Talk with Steve Jobs (A)",
            "topic": "Talk with Steve Jobs (A)"
        }
    else:
        context = {
            "speaker": "Talk with Steve Jobs (B)",
            "topic": "Talk with Steve Jobs (B)"
        }

    return render(request, "questionnaire/conversation_jobs.html", context)

## AB questions
def ab_questionnaire(request):
    user = User.objects.get(id=request.session["user_key"])
    comparison = request.session["ab_comparison_id"]

    questions = ABQuestion.objects.all().order_by("id")
    # Example: comparison already determined earlier

    if request.method == "POST":
        for question in questions:
            choice = request.POST.get(f"q_{question.id}")
            ABAnswer.objects.create(
                user=user,
                question=question,
                comparison_id=comparison,
                choice=choice
            )
        return HttpResponseRedirect(reverse("questionnaire:done"))

    return render(request, "questionnaire/ab_questions.html", {"questions": questions})

def advance_state(request):
    phase = request.session.get("phase_state")
    model_index = request.session.get("model_index")
    model_order = request.session.get("model_order")

    if phase == "model":
        request.session["phase_state"] = "washout"
        # finished interacting with a model
        if model_index >= len(model_order) - 1:
            request.session["phase_state"] = "done"

    elif phase == "washout":
        # finished washout screen
        request.session["model_index"] = model_index + 1

        if request.session["model_index"] >= len(model_order):
            request.session["phase_state"] = "done"
        else:
            request.session["phase_state"] = "model"

def advance_phase(request):
    advance_state(request)
    return JsonResponse({"status": "ok"})

## Conversation timer
def get_start_time(request, session_var):
    if session_var not in request.session:
        start_time = timezone.now()
        request.session[session_var] = start_time.timestamp()
        return start_time
    else:
        start_ts = request.session[session_var]
        start_time = timezone.datetime.fromtimestamp(
            start_ts,
            tz=timezone.get_current_timezone()
        )
        return start_time

def start_experiment(request):
    model_index = request.session.get("model_index")
    start_time = get_start_time(request, f"timer_model_{model_index}")
    expires_at = start_time + timedelta(minutes=settings.CONVERSATION_DURATION) # Conversation time

    return JsonResponse({
        "expires_at": expires_at.isoformat()
    })


def done(request):
    return render(request, "questionnaire/done.html")

def appendix(request):
    return render(request, "questionnaire/appendix.html")
