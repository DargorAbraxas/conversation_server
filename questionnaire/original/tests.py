from django.test import TestCase
from datetime import datetime

from .models import Answer, Question, User
from .create_questions import create_questions, QUESTIONNAIRE_QUESTIONS

class QuestionModelTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        Question.objects.create(id=6, question="Test Question", type="testing_type")

    def test_question_content(self):
        '''
        Test the content of the Question model.
        '''
        question = Question.objects.get(id=6)
        self.assertEqual(str(question), "Question id: 6")
        self.assertEqual(question.question, "Test Question")
        self.assertEqual(question.type, "testing_type")
    
class CreateQuestionsTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        create_questions()

    def test_create_questions(self):
        '''
        Test the create_questions function to ensure it saves questions correctly.
        '''
        self.assertEqual(Question.objects.count(), len(QUESTIONNAIRE_QUESTIONS))

    def test_questions_types(self):
        '''
        Test the correct amount of questions for each type.
        '''
        self.assertEqual(Question.objects.filter(type="preference").count(), 3)
        self.assertEqual(Question.objects.filter(type="engaging").count(), 6)
        self.assertEqual(Question.objects.filter(type="interesting").count(), 4)
        self.assertEqual(Question.objects.filter(type="human").count(), 2)
        self.assertEqual(Question.objects.filter(type="knowledge").count(), 6)
        self.assertEqual(Question.objects.filter(type="optional").count(), 2)

    def test_get_question_by_id(self):
        '''
        Test retrieving a question by its ID.
        '''
        question = Question.objects.get(id=1)
        self.assertEqual(question.type, "preference")
        question = Question.objects.get(id=4)
        self.assertEqual(question.question, "Which speaker is more engaging to talk to?")

        with self.assertRaises(Question.DoesNotExist):
            Question.objects.get(id=24)

class UserModelTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        User.objects.create(age=30, country="EC", sex="male", education="phd")
        cls.creation_date = datetime.now().strftime('%Y%m%d-%H%M%S')

    def test_user_content(self):
        '''
        Test the correct creation
        '''
        user = User.objects.get(id=1)
        self.assertEqual(str(user), "User id: 1")
        self.assertEqual(user.age, 30)
        self.assertEqual(user.country, "EC")
        self.assertEqual(user.sex, "male")
        self.assertEqual(user.education, "phd")
        self.assertIn(self.creation_date, user.username)

class AnswerModelTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = User.objects.create(age=30, country="EC", sex="male", education="phd")
        cls.creation_date = datetime.now().strftime('%Y%m%d-%H%M%S')
        question = Question.objects.create(id=1, question="Test Question", type="testing_type")
        Answer.objects.create(user=user, question=question, answer="Test Answer")

    def test_answer_content(self):
        '''
        Test the content of the Answer model.
        '''
        answer = Answer.objects.get(id=1)
        self.assertIn(f"Answer to question: Test Question by user: {self.creation_date}", str(answer))
        self.assertEqual(answer.answer, "Test Answer")

        self.assertIsNotNone(answer.user)
        self.assertEqual(answer.user.age, 30)

        self.assertIsNotNone(answer.question)
        self.assertEqual(answer.question.id, 1)
        self.assertEqual(answer.question.question, "Test Question")

        user = User.objects.get(id=1)
        self.assertEqual(user.answer_set.count(), 1) 

        self.assertEqual(user.answer_set.get(question__question="Test Question"), answer)
        
from questionnaire.create_questions import create_questions
from django.test import Client

class OptionsViewTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        create_questions()
        User.objects.create(age=50, country="DK", sex="female", education="masters")
    
    def test_options_logic(self):
        '''
        Test the logic in the view that handles which options should be showed
        '''
        user = User.objects.get(id=1)
        client = Client()
        session = client.session
        session["user_key"] = user.id
        session.save()

        # Show all the options
        res = client.get("/options/")
        self.assertIn(("trump", "Trump"), res.context["form"].fields["speaker"].choices)
        self.assertIn(("biden", "Biden"), res.context["form"].fields["speaker"].choices)
        self.assertIn(("obama", "Obama"), res.context["form"].fields["speaker"].choices)


        # Insert one answer
        client.post("/options/", {"speaker": "trump"})
        self.assertEqual(user.answer_set.get(question__question="Preferred").answer, "trump")

        # Check that the other 2 options show
        res = client.get("/options/")
        self.assertNotIn(("trump", "Trump"), res.context["form"].fields["speaker"].choices)
        self.assertIn(("biden", "Biden"), res.context["form"].fields["speaker"].choices)
        self.assertIn(("obama", "Obama"), res.context["form"].fields["speaker"].choices)
    

        # Second answer
        client.post("/options/", {"speaker": "biden"})
        self.assertEqual(user.answer_set.get(question__question="Least").answer, "biden")

        res = client.get("/options/")
        self.assertNotIn(("trump", "Trump"), res.context["form"].fields["speaker"].choices)
        self.assertNotIn(("biden", "Biden"), res.context["form"].fields["speaker"].choices)
        self.assertIn(("obama", "Obama"), res.context["form"].fields["speaker"].choices)
        

        # Third answer
        client.post("/options/", {"speaker": "obama"})
        self.assertEqual(user.answer_set.get(question__question="Neutral").answer, "obama")
        res = client.get("/options/")
        
        # Now redirects to other site
        self.assertRedirects(res, "/place/")
