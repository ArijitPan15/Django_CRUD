from django.test import TestCase
from django.urls import reverse

from studentapp.models import Stream
from .models import Subject


class SubjectTests(TestCase):
    def setUp(self):
        self.science = Stream.objects.create(name="Science", description="")
        self.arts = Stream.objects.create(name="Arts", description="")
        self.url = reverse("add_subject")

    def test_create_subject(self):
        response = self.client.post(self.url, {"stream_id": self.science.pk, "subject_name": " Physics "})
        self.assertEqual(response.status_code, 201)
        self.assertTrue(Subject.objects.filter(name="Physics", stream=self.science).exists())
        self.assertIn("Physics", response.json()["subjects"])

    def test_list_renders_stream_names(self):
        Subject.objects.create(name="Physics", stream=self.science)
        response = self.client.get(reverse("subject_list"))
        self.assertContains(response, "Physics")
        self.assertContains(response, "Science")

    def test_duplicate_name_in_same_stream_is_rejected(self):
        Subject.objects.create(name="Physics", stream=self.science)
        response = self.client.post(self.url, {"stream_id": self.science.pk, "subject_name": "Physics"})
        self.assertEqual(response.status_code, 400)

    def test_duplicate_name_across_streams_is_rejected_by_current_schema(self):
        Subject.objects.create(name="Physics", stream=self.science)
        response = self.client.post(self.url, {"stream_id": self.arts.pk, "subject_name": "Physics"})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Subject.objects.filter(name="Physics").count(), 1)

    def test_invalid_stream_id(self):
        response = self.client.post(self.url, {"stream_id": "abc", "subject_name": "Math"})
        self.assertEqual(response.status_code, 400)

    def test_overflowing_stream_id(self):
        response = self.client.post(self.url, {"stream_id": "9" * 80, "subject_name": "Math"})
        self.assertEqual(response.status_code, 400)

    def test_missing_stream(self):
        response = self.client.post(self.url, {"stream_id": 99999, "subject_name": "Math"})
        self.assertEqual(response.status_code, 400)

    def test_empty_subject_name(self):
        response = self.client.post(self.url, {"stream_id": self.science.pk, "subject_name": "  "})
        self.assertEqual(response.status_code, 400)

    def test_subject_name_maximum_length(self):
        response = self.client.post(self.url, {"stream_id": self.science.pk, "subject_name": "x" * 101})
        self.assertEqual(response.status_code, 400)

    def test_creation_requires_post(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)
