from django import forms
from pycountries import Country
from .models import User, Question

from django.core.exceptions import ValidationError

class ConsentForm(forms.Form):
    consent = forms.BooleanField(
        label="I have read the terms and conditions and hereby consent to AAU processing my data in accordance with the above purpose and information",
        widget=forms.CheckboxInput(attrs={
            "class": "consent-label"
        })
    )

    def clean_consent(self):
        consent = self.cleaned_data["consent"]

        if not consent:
            raise ValidationError("You must agree to the terms and give consent to proceed.")
        
        return consent


class ParticipantForm(forms.Form):
    age = forms.IntegerField(
        label="Your age",
        min_value=0,
        max_value=100,
        widget=forms.NumberInput(attrs={
            "size": 8,
            "class": "age-input"
        })
    )

    gender = forms.ChoiceField(
        label="Choose your preferred gender",
        choices = [(key, value) for key, value in User.GENDER_CHOICES.items()],
        widget=forms.RadioSelect(attrs={
            "class": "radio-label"
        })
    )

    education = forms.ChoiceField(
        label="Choose your education completed level",
        choices = [(key, value) for key, value in User.EDUCATION_CHOICES.items()],
        widget=forms.RadioSelect(attrs={
            "class": "radio-label"
        })
    )

    country = forms.ChoiceField(
        label="Choose your country of residence",
        choices=[(country.value, country.name) for country in Country],
        widget=forms.Select(attrs={
            "class": "country-select"
        })
    )

    familiarity_character = forms.ChoiceField(
        label="How familiar are you with Steve Jobs? (1: not at all - 7: Very much)",
        choices=User.LIKERT_1_7,
        widget=forms.RadioSelect(attrs={
            "class": "likert-scale"
        })
    )

    familiarity_company = forms.ChoiceField(
        label="How familiar are you with Apple products? (1: not at all - 7: Very much)",
        choices=User.LIKERT_1_7,
        widget=forms.RadioSelect(attrs={
            "class": "likert-scale"
        })
    )


class SpeakerForm(forms.Form):
    def __init__(self, prev_ans, *args, **kwargs):
        super().__init__(*args, **kwargs)
        default_choices = {
            "trump": "Trump",
            "obama": "Obama",
            "biden": "Biden"
        }

        for item in prev_ans:
            if item in default_choices.keys():
                default_choices.pop(item)
        
        self.fields["speaker"].choices = [(key, val) for key, val in default_choices.items()]

    speaker = forms.ChoiceField(
        label="Your choice",
        widget=forms.RadioSelect(attrs={
            "class": "radio-label"
        })
    )


class QuestionnaireForm(forms.Form):
    default_choices = {
        "trump": "Trump",
        "obama": "Obama",
        "biden": "Biden"
    }

    ## Check this, breaks async
    # questionnaire_questions = Question.objects.exclude(type__in=("preference", "optional"))

    # # Refactor this
    # for question in questionnaire_questions:
    #     cmd = f"question_{question.id} = forms.ChoiceField(\
    #         label=question.question,\
    #         choices = {[(key, val) for key, val in default_choices.items()]},\
    #         widget=forms.RadioSelect(attrs={{\
    #             'class': 'radio-label'\
    #         }})\
    #     )"
    #     exec(cmd)
    
    # optional_questions = Question.objects.filter(type="optional")
    # for optional in optional_questions:
    #     cmd = f"question_{optional.id} = forms.CharField(\
    #         label=optional.question,\
    #         required=False,\
    #         widget=forms.TextInput(attrs={{\
    #             'class': 'radio-label'\
    #         }})\
    #     )"
    #     exec(cmd)
