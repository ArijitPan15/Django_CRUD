# Django CSV export helper

A small, dependency-free example for exporting query results as CSV from a
Django application. The helper keeps column order explicit, handles missing
values, rejects unexpected keys, and protects spreadsheet users from common
formula-injection payloads by default.

## Files

- `csv_export.py`: reusable CSV serialization function.
- `test_csv_export.py`: standard-library unit tests.

## Run the tests

From this directory:

```bash
python -m unittest -v
```

## Use it in a Django view

```python
from django.http import HttpResponse
from .csv_export import build_csv


def export_students(request):
    students = Student.objects.values("name", "email").iterator()
    content = build_csv(students, ["name", "email"])

    response = HttpResponse(content, content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="students.csv"'
    return response
```

Use authentication and authorization checks in the view before exporting
private records. Limit or paginate large exports according to application
needs. Formula protection is a practical mitigation for spreadsheet software,
not a universal guarantee for every CSV consumer.
