from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.shortcuts import render
from django.template.loader import render_to_string
from django.views.decorators.http import require_GET, require_POST

from studentapp.models import Stream
from .models import Subject


@require_GET
def subject_list(request):
    streams = Stream.objects.order_by("pk")
    subjects = Subject.objects.select_related("stream").order_by("pk")
    return render(
        request,
        "subjectapp/add_subject.html",
        {"streams": streams, "subjects": subjects},
    )


@require_POST
def add_subject(request):
    name = request.POST.get("subject_name", "").strip()
    if not name or len(name) > Subject._meta.get_field("name").max_length:
        return JsonResponse({"message": "Subject name must contain 1–100 characters"}, status=400)

    try:
        stream_id = int(request.POST.get("stream_id", ""))
    except (TypeError, ValueError):
        return JsonResponse({"message": "Select a valid stream"}, status=400)

    if not 1 <= stream_id <= 2**63-1:
        return JsonResponse({"message": "Select a valid stream"}, status=400)
    stream = Stream.objects.filter(pk=stream_id).first()
    if stream is None:
        return JsonResponse({"message": "Stream not found"}, status=400)

    # Subject.name is globally unique in the existing model and migration.
    try:
        with transaction.atomic():
            Subject.objects.create(name=name, stream=stream)
    except IntegrityError:
        return JsonResponse({"message": "Subject name already exists"}, status=400)

    subjects = Subject.objects.select_related("stream").order_by("pk")
    html = render_to_string("partial/subject_rows.html", {"subjects": subjects}, request=request)
    return JsonResponse({"subjects": html, "message": "Subject added successfully"}, status=201)
