from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Quiz, Course

class AuthTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password123')
        self.client = Client()

    def test_login(self):
        response = self.client.post(reverse('user_login'), {'username': 'testuser', 'password': 'password123'}, follow=True)
        self.assertEqual(response.status_code, 200) 

class QuizCRUDTestCase(TestCase):
    def test_quiz_creation(self):
        course = Course.objects.create(name="Test Course")
        quiz = Quiz.objects.create(title="Test Quiz", passing_score=50, time_limit=10, course=course)
        self.assertEqual(Quiz.objects.count(), 1)
        self.assertEqual(quiz.title, "Test Quiz")
