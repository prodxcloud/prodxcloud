from django.test import TestCase
from django.contrib.auth import get_user_model

User = get_user_model()


class UserCreationTest(TestCase):
    def test_user_creation(self):
        """Creating a user should succeed without subscription models."""
        user = User.objects.create_user(email='test@vxcloud.io', username='testuser', password='pass1234')
        self.assertIsNotNone(user)
        self.assertEqual(user.email, 'test@vxcloud.io')
        self.assertIsNone(user.subscription)
