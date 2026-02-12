from django.contrib import admin
from .models import QuoteQuestion, QuoteOption, ABQuestion, User, QuoteAnswer, ABAnswer

# For Users in admin panel
class QuoteAnswerInline(admin.TabularInline):
    model = QuoteAnswer
    extra = 0
    readonly_fields = ("question_text", "ranking", "created_at")

    def question_text(self, obj):
        return obj.question.text

    question_text.short_description = "Question Text"

class ABAnswerInline(admin.TabularInline):
    model = ABAnswer
    extra = 0
    readonly_fields = ("question_text", "choice", "choice_key", "created_at")

    def question_text(self, obj):
        return obj.question.text

    question_text.short_description = "Question Text"

    def choice_key(self, obj):
        chosen = obj.choice # Letter
        if chosen == "A":
            return obj.comparison.label_a
        else:
            return obj.comparison.label_b

    choice_key.short_description = "Model chosen"

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("id", "created_at")
    list_filter = ("id", "created_at")
    search_fields = ("id", "created_at")
    inlines = [QuoteAnswerInline, ABAnswerInline]


## For adding/removing questions
class QuoteOptionInline(admin.TabularInline):
    model = QuoteOption
    extra = 3

@admin.register(QuoteQuestion)
class QuoteQuestionAdmin(admin.ModelAdmin):
    inlines = [QuoteOptionInline]

@admin.register(QuoteOption)
class QuoteOptionAdmin(admin.ModelAdmin):
    list_display = ("id", "quote_question")

@admin.register(ABQuestion)
class ABQuestionAdmin(admin.ModelAdmin):
    search_fields = ("text",)
    list_display = ("id", "text")

