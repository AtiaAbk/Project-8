# Workshop Registration Portal

A Django web application where visitors can browse workshops, search and paginate through the catalog, submit registrations, receive a generated `REG-XXXXXXXX` reference ID, and check their registration status. Staff manage workshops and registrations through Django admin.

## Setup Instructions

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py createsuperuser
```

## Run Instructions

```bash
source .venv/bin/activate
python manage.py runserver
```

Then open `http://127.0.0.1:8000/` in your browser.

## Run Tests

```bash
source .venv/bin/activate
python manage.py test
```

## Routes

| Method | Route | Purpose |
| --- | --- | --- |
| `GET` | `/` | Workshop catalog, search (`?q=`), and pagination (`?page=`) |
| `GET` | `/workshops/<int:pk>/` | Workshop details page |
| `GET` / `POST` | `/register/` | Public registration form (supports `?workshop=<id>` preselection) |
| `GET` | `/register/success/<str:registration_id>/` | Registration confirmation page |
| `GET` / `POST` | `/registration-status/` | Public registration status lookup |
| `GET` | `/admin/` | Django admin interface |
