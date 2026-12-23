================================================================================
                        WORKSHOP REGISTRATION PORTAL
================================================================================

DESCRIPTION
-----------
A Django web application where visitors can browse workshops, search and
paginate through the catalog, submit registrations, receive a generated
REG-XXXXXXXX reference ID, and check their registration status. Staff manage
workshops and registrations through Django admin.


FEATURES
--------
- Public workshop catalog with case-insensitive title/code search and
  3-per-page pagination (search query preserved across pages)
- Workshop details page with preselected registration link for open workshops
  and closed-registration notice for closed workshops
- Public registration form with server-side validation, open-workshop filtering,
  and preserved inputs on validation errors
- Automatic unique 12-character registration ID generation (REG-XXXXXXXX)
- Public registration status lookup (case-insensitive) with clear error
  handling for empty, invalid-format, or unknown IDs
- Django admin configuration with search, filters, read-only fields, inline
  registrations on workshops, and status editing


TECH STACK
----------
- Python 3
- Django 6.1
- SQLite
- HTML & CSS


PROJECT STRUCTURE
-----------------
Project-8/
|-- config/                     Django project settings and root URLs
|-- workshops/                  Main application
|   |-- management/commands/    Custom management commands (seed_data.py)
|   |-- migrations/             Database migrations
|   |-- static/workshops/       CSS stylesheet (style.css)
|   |-- templates/workshops/    HTML templates
|   |-- admin.py                Django admin configuration
|   |-- forms.py                RegistrationForm and StatusLookupForm
|   |-- models.py               Workshop and Registration models
|   |-- tests.py                Automated test suite
|   |-- urls.py                 Application URL routes
|   `-- views.py                View functions
|-- db.sqlite3                  SQLite database with sample data
|-- manage.py                   Django management script
|-- README.md                   Markdown README
|-- README.txt                  Plain-text README
`-- requirements.txt            Python dependencies


SETUP INSTRUCTIONS
------------------
1. Create and activate a virtual environment:
   python3 -m venv .venv
   source .venv/bin/activate

2. Install dependencies:
   pip install -r requirements.txt

3. Apply database migrations:
   python manage.py migrate

4. Load demonstration data (7 workshops, 3 registrations):
   python manage.py seed_data

5. (Optional) Create an admin superuser:
   python manage.py createsuperuser


RUN INSTRUCTIONS
----------------
1. Start the development server:
   python manage.py runserver

2. Open in your browser:
   http://127.0.0.1:8000/

3. Run the automated test suite:
   python manage.py test


ROUTES
------
Method       Route                                      Purpose
-----------  -----------------------------------------  ------------------------
GET          /                                          Workshop catalog, search,
                                                        and pagination
GET          /workshops/<int:pk>/                       Workshop details page
GET / POST   /register/                                 Public registration form
                                                        (?workshop=<id> supported)
GET          /register/success/<str:registration_id>/   Registration confirmation
GET / POST   /registration-status/                      Status lookup form
GET          /admin/                                    Django admin interface
================================================================================
