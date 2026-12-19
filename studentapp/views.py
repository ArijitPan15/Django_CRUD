from django.db import IntegrityError, transaction
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render
from django.template.loader import render_to_string
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .models import Stream


def _stream_rows(request):
    return render_to_string(
        "partial/stream_rows.html",
        {"streams": Stream.objects.order_by("pk")},
        request=request,
    )


def _stream_input(request):
    name = request.POST.get("stream_name", "").strip()
    description = request.POST.get("stream_description", "").strip()
    if not name:
        return None, JsonResponse({"message": "Stream name should be provided"}, status=400)
    if len(name) > Stream._meta.get_field("name").max_length:
        return None, JsonResponse({"message": "Stream name must be at most 100 characters"}, status=400)
    return (name, description), None


@require_GET
def stream_list(request: HttpRequest) -> HttpResponse:
    return render(request, "studentapp/add_stream.html", {"streams": Stream.objects.order_by("pk")})


@require_http_methods(["GET", "POST"])
def add_stream(request: HttpRequest):
    if request.method == "GET":
        return stream_list(request)
    values, error = _stream_input(request)
    if error is not None:
        return error
    name, description = values
    try:
        with transaction.atomic():
            Stream.objects.create(name=name, description=description)
    except IntegrityError:
        return JsonResponse({"message": "Stream already exists"}, status=400)
    return JsonResponse({"streams": _stream_rows(request), "message": "Stream added successfully"}, status=201)


@require_POST
def edit_stream(request: HttpRequest, id: int):
    stream = Stream.objects.filter(pk=id).first()
    if stream is None:
        return JsonResponse({"message": "Stream not found"}, status=404)
    values, error = _stream_input(request)
    if error is not None:
        return error
    name, description = values
    try:
        with transaction.atomic():
            changed = Stream.objects.filter(pk=id).update(name=name, description=description)
    except IntegrityError:
        return JsonResponse({"message": "Stream already exists"}, status=400)
    if not changed:
        return JsonResponse({"message": "Stream not found"}, status=404)
    return JsonResponse({"streams": _stream_rows(request), "message": "Stream updated successfully"})


@require_POST
def delete_stream(request: HttpRequest, stream_id: int):
    stream = Stream.objects.filter(pk=stream_id).first()
    if stream is None:
        return JsonResponse({"message": "Stream not found"}, status=404)
    stream.delete()
    return JsonResponse({"streams": _stream_rows(request), "message": "Stream deleted successfully"})
