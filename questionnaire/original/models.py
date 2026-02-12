from django.db import models
from django.core.validators import MaxValueValidator
from pycountries import Country

class User(models.Model):
    def __str__(self):
        return f"Participant {self.id} ({self.age}, {self.country})"

    def get_country_choices():
        return { country.value: country.name for country in Country }
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    age = models.PositiveIntegerField(validators=[MaxValueValidator(100)])

    GENDER_CHOICES = {
        "male": "Male",
        "female": "Female",
        "other": "Other",
        "not": "Prefer not to say"
    }

    gender = models.CharField(
        max_length=6,
        choices=GENDER_CHOICES,
        default=None,
        null=True,
        blank=True
    )

    country = models.CharField(max_length=2, choices=get_country_choices, default=None)

    EDUCATION_CHOICES = {
        "none": "No degree completed",
        "elementary": "Elementary School (basic education)",
        "high_school": "High School",
        "bachelor": "Bachelor's Degree",
        "master": "Master's Degree",
        "phd": "PhD or higher"
    }

    education = models.CharField(choices=EDUCATION_CHOICES, default=None)

    LIKERT_1_7 = [(i, str(i)) for i in range(1, 8)]
    familiarity_character = models.IntegerField(
        choices=LIKERT_1_7,
        null=True,
        blank=True,
        help_text="How familiar are you with Steve Jobs? (1-7)"
    )

    familiarity_company = models.IntegerField(
        choices=LIKERT_1_7,
        null=True,
        blank=True,
        help_text="How familiar are you with Apple products? (1-7)"
    )

    def __str__(self):
        return f"User id: {self.id}"


# General questions from first experiment
class Question(models.Model):
    id = models.IntegerField(primary_key=True)
    question = models.TextField()
    type = models.CharField()

    def __str__(self):
        return f"Question id: {self.id}"

# General answers from first experiment
class Answer(models.Model): 
    user = models.ForeignKey(User, on_delete=models.DO_NOTHING)
    question = models.ForeignKey(Question, on_delete=models.DO_NOTHING)
    answer = models.CharField()

    def __str__(self):
        return f"Answer to question: {self.question.question} by user: {self.user.username}"

####### Second experiment #######
# Quotes questions
class QuoteQuestion(models.Model):
    text = models.TextField()

    def __str__(self):
        return f"Quote question {self.id}"
    
# Stores text, audio, and which model the option came from
class QuoteOption(models.Model):
    quote_question = models.ForeignKey(
        QuoteQuestion,
        related_name="options",
        on_delete=models.CASCADE
    )
    model_source = models.TextField()
    text = models.TextField()
    audio = models.FileField(
        upload_to="audio",
        blank=True,
        null=True
    )

    def __str__(self):
        return f"Option from {self.model_source} of question {self.quote_question.id}"

class QuoteAnswer(models.Model):
    question = models.ForeignKey(
        QuoteQuestion,
        on_delete=models.CASCADE,
        related_name="answers"
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="quote_answers"
    )
    ranking = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "question"],
                name="unique_user_question_answer"
            )
        ]

# For AB questions
class ABQuestion(models.Model):
    text = models.TextField()

    def __str__(self):
        return f"AB question {self.id}"

class ABComparison(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="ab_comparison"
    )
    label_a = models.CharField(max_length=100)
    label_b = models.CharField(max_length=100)

class ABAnswer(models.Model):
    question = models.ForeignKey(
        ABQuestion,
        on_delete=models.CASCADE,
        related_name="answers"
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="ab_answers"
    )

    comparison = models.ForeignKey(ABComparison, on_delete=models.CASCADE)
    choice = models.CharField(
        max_length=1,
        choices=[("A", "A"), ("B", "B")]
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "question"],
                name="unique_user_question_abanswer"
            )
        ]
