"""Conditional GET demo for Django (Python 3.10+).
Run: python examples/conditional_http.py
Requires Django; no database or project settings required.
The response is public demo data, never user-specific. A strong ETag hashes
the exact UTF-8 representation. Django handles weak If-None-Match comparison,
wildcards and 304 responses via its conditional decorator.
"""
import hashlib
import json
import unittest

from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.http import condition, require_safe

PAYLOAD = json.dumps({"streams": ["Science", "Arts"]},
                     separators=(",", ":")).encode("utf-8")


def etag(request):
    return '"' + hashlib.sha256(PAYLOAD).hexdigest() + '"'


@require_safe
@condition(etag_func=etag)
def catalog(request):
    return HttpResponse(
        b"" if request.method == "HEAD" else PAYLOAD,
        content_type="application/json",
        headers={"Content-Length": str(len(PAYLOAD)),
                 "Cache-Control": "no-cache"},
    )


class ConditionalTests(unittest.TestCase):
    def setUp(self):
        from django.test import RequestFactory
        self.factory = RequestFactory()

    def test_get(self):
        response = catalog(self.factory.get("/"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(json.loads(response.content)["streams"][0], "Science")
        self.assertEqual(response["ETag"], etag(None))

    def test_matching(self):
        for tag in (etag(None), "W/" + etag(None), "*"):
            with self.subTest(tag=tag):
                response = catalog(self.factory.get("/", HTTP_IF_NONE_MATCH=tag))
                self.assertEqual(response.status_code, 304)
                self.assertEqual(response.content, b"")

    def test_stale(self):
        response = catalog(self.factory.get("/", HTTP_IF_NONE_MATCH='"old"'))
        self.assertEqual(response.status_code, 200)

    def test_head(self):
        response = catalog(self.factory.head("/"))
        self.assertEqual(response.content, b"")
        self.assertEqual(response["Content-Length"], str(len(PAYLOAD)))

    def test_post_rejected(self):
        self.assertEqual(catalog(self.factory.post("/")).status_code, 405)


if __name__ == "__main__":
    if not settings.configured:
        settings.configure(DEFAULT_CHARSET="utf-8", SECRET_KEY="local-demo-only")
    unittest.main()
