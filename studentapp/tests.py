from django.test import TestCase
from django.urls import reverse

from .models import Stream


class StreamTests(TestCase):
    def setUp(self):
        self.stream = Stream.objects.create(name="Science", description="Original")

    def test_list_displays_stream(self):
        response = self.client.get(reverse("stream_list"))
        self.assertContains(response, "Science")

    def test_create_trims_name(self):
        response = self.client.post(reverse("_add"), {"stream_name": " Arts ", "stream_description": " Study "})
        self.assertEqual(response.status_code, 201)
        self.assertTrue(Stream.objects.filter(name="Arts", description="Study").exists())

    def test_create_rejects_blank_name(self):
        response = self.client.post(reverse("_add"), {"stream_name": "  "})
        self.assertEqual(response.status_code, 400)

    def test_create_rejects_missing_fields_without_exception(self):
        response = self.client.post(reverse("_add"), {})
        self.assertEqual(response.status_code, 400)

    def test_create_rejects_long_name(self):
        response = self.client.post(reverse("_add"), {"stream_name": "x" * 101})
        self.assertEqual(response.status_code, 400)

    def test_duplicate_create(self):
        response = self.client.post(reverse("_add"), {"stream_name": "Science"})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Stream.objects.filter(name="Science").count(), 1)

    def test_update_succeeds(self):
        response = self.client.post(reverse("_edit", args=[self.stream.pk]), {"stream_name": "Biology", "stream_description": "Updated"})
        self.assertEqual(response.status_code, 200)
        self.stream.refresh_from_db()
        self.assertEqual(self.stream.name, "Biology")

    def test_update_rejects_conflict(self):
        Stream.objects.create(name="Arts", description="")
        response = self.client.post(reverse("_edit", args=[self.stream.pk]), {"stream_name": "Arts"})
        self.assertEqual(response.status_code, 400)
        self.stream.refresh_from_db()
        self.assertEqual(self.stream.name, "Science")

    def test_update_missing_stream_returns_404(self):
        response = self.client.post(reverse("_edit", args=[9999]), {"stream_name": "Arts"})
        self.assertEqual(response.status_code, 404)

    def test_delete_requires_post(self):
        url = reverse("delete_stream", args=[self.stream.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertTrue(Stream.objects.filter(pk=self.stream.pk).exists())

    def test_delete_existing_stream(self):
        response = self.client.post(reverse("delete_stream", args=[self.stream.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Stream.objects.filter(pk=self.stream.pk).exists())

    def test_delete_missing_stream_returns_404(self):
        response = self.client.post(reverse("delete_stream", args=[9999]))
        self.assertEqual(response.status_code, 404)
