from django.test import TestCase
from django.urls import reverse


class HomeTests(TestCase):
    def test_home(self):
        self.assertContains(self.client.get(reverse("_home")), "Welcome to Home")

    def test_home_rejects_post(self):
        self.assertEqual(self.client.post(reverse("_home")).status_code, 405)
