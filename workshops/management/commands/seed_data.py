from datetime import date

from django.core.management.base import BaseCommand

from workshops.models import Registration, Workshop


class Command(BaseCommand):
    """Populate the database with demonstration workshops and registrations."""

    help = 'Seed demonstration workshops and registrations'

    def handle(self, *args, **options):
        workshops_data = [
            {
                'code': 'PY101',
                'title': 'Python Fundamentals',
                'description': 'Learn Python syntax, data structures, functions, and file handling.',
                'duration': '4 weeks',
                'venue': 'Room 204, Science Building',
                'scheduled_date': date(2027, 2, 10),
                'registration_open': True,
            },
            {
                'code': 'PY201',
                'title': 'Python for Data Analysis',
                'description': 'Explore data cleaning, transformation, and visualization with Python.',
                'duration': '3 weeks',
                'venue': 'Online',
                'scheduled_date': date(2027, 2, 24),
                'registration_open': True,
            },
            {
                'code': 'PY301',
                'title': 'Python Web Development with Django',
                'description': 'Build database-backed web applications using Django models, forms, and templates.',
                'duration': '5 weeks',
                'venue': 'Lab 101, Tech Center',
                'scheduled_date': date(2027, 3, 5),
                'registration_open': True,
            },
            {
                'code': 'PY401',
                'title': 'Python Automation & Scripting',
                'description': 'Automate repetitive tasks, API calls, and report generation in Python.',
                'duration': '12 hours',
                'venue': 'Online',
                'scheduled_date': date(2027, 3, 18),
                'registration_open': True,
            },
            {
                'code': 'SQL105',
                'title': 'SQL & Relational Databases',
                'description': 'Master table design, joins, indexing, and analytical queries.',
                'duration': '2 weeks',
                'venue': 'Room 110, Main Hall',
                'scheduled_date': date(2027, 4, 2),
                'registration_open': True,
            },
            {
                'code': 'WEB110',
                'title': 'HTML & CSS Layout Workshop',
                'description': 'Build responsive, accessible web pages with modern Flexbox and Grid.',
                'duration': '10 hours',
                'venue': 'Online',
                'scheduled_date': date(2027, 4, 15),
                'registration_open': True,
            },
            {
                'code': 'GIT100',
                'title': 'Git & Collaborative Workflows',
                'description': 'Branching, merging, pull requests, and resolving conflicts.',
                'duration': '6 hours',
                'venue': 'Room 302, Tech Center',
                'scheduled_date': date(2027, 1, 20),
                'registration_open': False,
            },
        ]

        created_workshops = {}
        for item in workshops_data:
            workshop, _ = Workshop.objects.get_or_create(
                code=item['code'],
                defaults=item,
            )
            created_workshops[item['code']] = workshop

        if not Registration.objects.exists():
            Registration.objects.create(
                full_name='Alice Mercer',
                email='alice.mercer@example.com',
                phone='555-0101',
                workshop=created_workshops['PY101'],
                message='Looking forward to learning Python.',
                status=Registration.STATUS_PENDING,
            )
            Registration.objects.create(
                full_name='Brian Patel',
                email='brian.patel@example.com',
                phone='555-0102',
                workshop=created_workshops['PY201'],
                message='I have basic spreadsheet experience.',
                status=Registration.STATUS_CONFIRMED,
            )
            Registration.objects.create(
                full_name='Clara Novak',
                email='clara.novak@example.com',
                phone='555-0103',
                workshop=created_workshops['GIT100'],
                message='Schedule conflict came up.',
                status=Registration.STATUS_CANCELLED,
            )

        self.stdout.write(
            self.style.SUCCESS(
                f'Seeded {Workshop.objects.count()} workshops and {Registration.objects.count()} registrations.'
            )
        )
