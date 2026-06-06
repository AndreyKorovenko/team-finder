from django.test import TestCase
from django.urls import reverse
from .models import User

class UserRegistrationTest(TestCase):
    def test_user_registration(self):
        response = self.client.post(reverse('users:register'), {
            'email': 'test@test.com',
            'name': 'Test',
            'surname': 'User',
            'phone': '+79991234567',
            'password': 'testpass123',
            'password2': 'testpass123'
        })
        self.assertEqual(response.status_code, 302)  # Redirect after success
        self.assertTrue(User.objects.filter(email='test@test.com').exists())