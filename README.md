# Django CRUD – streams and subjects

A learning application built with Django, SQLite, Bootstrap, templates, and jQuery. It demonstrates MVT architecture and asynchronous form submissions for stream management and subject registration.

## Local setup

Use a fresh database and avoid running this development application in production.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/.

## Features

- Stream listing, creation, editing, and deletion.
- Subject registration and list display, linked to an existing stream.
- Django template rendering and Ajax updates.
- Input validation and explicit error responses.
- Stream deletion cascades to associated subjects because of the existing foreign key schema.
- Subject names are globally unique under the existing model.

## Routes

| Method | Path | Action |
|---|---|---|
| GET | / | Homepage |
| GET | /stream/ | List streams |
| GET/POST | /stream/add/ | Display the form or create a stream |
| POST | /stream/edit/{id}/ | Update a stream |
| POST | /stream/delete/{id} | Delete a stream |
| GET | /subject/ | List and register subjects |
| POST | /subject/add_subject/ | Create a subject |

## Regression tests

```bash
python manage.py check
python manage.py test
```

The tests cover CRUD operations, blank and oversized names, duplicate names, missing records, invalid stream IDs, and rejected unsupported HTTP methods.

This project is intended for local educational use. It does not include production authentication or authorization. The development database and settings should not be reused for deployment.
