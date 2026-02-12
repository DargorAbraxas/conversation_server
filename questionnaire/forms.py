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
