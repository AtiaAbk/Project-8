from datetime import date
import re

from django.db.models import ProtectedError
from django.test import TestCase
from django.urls import reverse

from workshops.models import Registration, Workshop


class WorkshopPortalTests(TestCase):
    def setUp(self):
        self.open_workshops = [
            Workshop.objects.create(
                code=f'PY10{i}',
                title=f'Python Workshop {i}',
                description='Python training',
                duration='2 weeks',
                venue='Online',
                scheduled_date=date(2027, 2, i + 1),
                registration_open=True,
            )
            for i in range(1, 5)
        ]
        self.extra_workshops = [
            Workshop.objects.create(
                code='SQL101',
                title='SQL Basics',
                description='SQL training',
                duration='1 week',
                venue='Room 101',
                scheduled_date=date(2027, 3, 1),
                registration_open=True,
            ),
            Workshop.objects.create(
                code='WEB101',
                title='Web Design',
                description='HTML and CSS',
                duration='1 week',
                venue='Online',
                scheduled_date=date(2027, 3, 2),
                registration_open=True,
            ),
        ]
        self.closed_workshop = Workshop.objects.create(
            code='GIT101',
            title='Git Essentials',
            description='Version control',
            duration='6 hours',
            venue='Room 202',
            scheduled_date=date(2027, 1, 15),
            registration_open=False,
        )

    def test_homepage_pagination_three_per_page(self):
        response = self.client.get(reverse('workshops:workshop_list'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['page_obj']), 3)
        self.assertContains(response, 'Page 1 of 3')

    def test_search_python_spans_multiple_pages_and_preserves_query(self):
        response = self.client.get(reverse('workshops:workshop_list'), {'q': 'python'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['page_obj']), 3)
        self.assertContains(response, 'Page 1 of 2')
        self.assertContains(response, 'value="python"')

        page2 = self.client.get(
            reverse('workshops:workshop_list'), {'q': 'python', 'page': 2}
        )
        self.assertEqual(page2.status_code, 200)
        self.assertEqual(len(page2.context['page_obj']), 1)
        self.assertContains(page2, 'value="python"')

    def test_search_by_code_and_unknown_term(self):
        response = self.client.get(reverse('workshops:workshop_list'), {'q': 'sql101'})
        self.assertContains(response, 'SQL Basics')

        empty = self.client.get(reverse('workshops:workshop_list'), {'q': 'nonexistent'})
        self.assertContains(empty, 'No workshops matched your search')

    def test_workshop_detail_open_closed_and_404(self):
        open_resp = self.client.get(
            reverse('workshops:workshop_detail', args=[self.open_workshops[0].pk])
        )
        self.assertEqual(open_resp.status_code, 200)
        self.assertContains(open_resp, 'Apply for this workshop')

        closed_resp = self.client.get(
            reverse('workshops:workshop_detail', args=[self.closed_workshop.pk])
        )
        self.assertEqual(closed_resp.status_code, 200)
        self.assertContains(closed_resp, 'Registration for this workshop is currently closed.')

        missing_resp = self.client.get(reverse('workshops:workshop_detail', args=[99999]))
        self.assertEqual(missing_resp.status_code, 404)

    def test_register_preselection_and_validation_and_success(self):
        w = self.open_workshops[0]
        get_resp = self.client.get(reverse('workshops:register'), {'workshop': w.pk})
        self.assertEqual(get_resp.status_code, 200)
        self.assertEqual(str(get_resp.context['form'].initial['workshop']), str(w.pk))

        invalid_resp = self.client.post(
            reverse('workshops:register'),
            {
                'full_name': 'Jane Doe',
                'email': 'not-an-email',
                'phone': '555-1234',
                'workshop': w.pk,
                'message': 'Hello',
            },
        )
        self.assertEqual(invalid_resp.status_code, 200)
        self.assertContains(invalid_resp, 'Enter a valid email address.')
        self.assertContains(invalid_resp, 'Jane Doe')

        valid_resp = self.client.post(
            reverse('workshops:register'),
            {
                'full_name': 'Jane Doe',
                'email': 'jane@example.com',
                'phone': '555-1234',
                'workshop': w.pk,
                'message': 'Excited!',
            },
        )
        self.assertEqual(Registration.objects.count(), 1)
        reg = Registration.objects.first()
        self.assertRegex(reg.registration_id, r'^REG-[0-9A-F]{8}$')
        self.assertEqual(reg.status, Registration.STATUS_PENDING)
        self.assertRedirects(
            valid_resp,
            reverse('workshops:register_success', args=[reg.registration_id]),
        )

        # Refreshing confirmation page does not create another registration
        refresh_resp = self.client.get(
            reverse('workshops:register_success', args=[reg.registration_id])
        )
        self.assertEqual(refresh_resp.status_code, 200)
        self.assertEqual(Registration.objects.count(), 1)

    def test_closed_workshop_registration_rejected(self):
        resp = self.client.post(
            reverse('workshops:register'),
            {
                'full_name': 'Jane Doe',
                'email': 'jane@example.com',
                'phone': '555-1234',
                'workshop': self.closed_workshop.pk,
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(Registration.objects.count(), 0)

    def test_status_lookup_case_insensitive_and_errors(self):
        reg = Registration.objects.create(
            full_name='John Smith',
            email='john@example.com',
            phone='555-9999',
            workshop=self.open_workshops[0],
        )
        resp = self.client.post(
            reverse('workshops:registration_status'),
            {'registration_id': reg.registration_id.lower()},
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, reg.registration_id)
        self.assertContains(resp, reg.workshop.title)
        self.assertContains(resp, 'Pending')

        empty_resp = self.client.post(
            reverse('workshops:registration_status'), {'registration_id': ''}
        )
        self.assertContains(empty_resp, 'Please enter a registration ID.')

        bad_resp = self.client.post(
            reverse('workshops:registration_status'), {'registration_id': 'BAD-123'}
        )
        self.assertContains(bad_resp, 'Invalid registration ID format.')

        unknown_resp = self.client.post(
            reverse('workshops:registration_status'), {'registration_id': 'REG-00000000'}
        )
        self.assertContains(unknown_resp, 'No registration was found')

    def test_workshop_protected_from_deletion(self):
        Registration.objects.create(
            full_name='Protected User',
            email='prot@example.com',
            phone='555-0000',
            workshop=self.open_workshops[0],
        )
        with self.assertRaises(ProtectedError):
            self.open_workshops[0].delete()
