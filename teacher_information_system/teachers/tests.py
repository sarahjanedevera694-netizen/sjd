from django.conf import settings
from django.test import TestCase
from django.urls import reverse

from .models import Teacher


class TeacherWorkflowTests(TestCase):
    # The shared portal routes teachers to a separate database.
    databases = set(settings.DATABASES)

    @classmethod
    def setUpTestData(cls):
        cls.teacher = Teacher.objects.create(
            teacher_id='TC-010', first_name='Existing', last_name='Teacher',
            email='existing@example.com', department='IT',
        )

    def teacher_data(self, **changes):
        data = {
            'teacher_id': 'TC-001', 'first_name': 'New', 'last_name': 'Teacher',
            'email': 'new@example.com', 'department': 'IT', 'contact_number': '',
        }
        data.update(changes)
        return data

    def test_create_saves_the_entered_teacher_id(self):
        response = self.client.post(reverse('teacher_create'), self.teacher_data())
        self.assertRedirects(response, reverse('teacher_list'))
        teacher = Teacher.objects.get(email='new@example.com')
        self.assertEqual(teacher.teacher_id, 'TC-001')
        self.assertEqual(teacher.middle_name, '')

    def test_create_saves_and_displays_middle_name(self):
        response = self.client.post(
            reverse('teacher_create'), self.teacher_data(middle_name='Santos'),
        )
        self.assertRedirects(response, reverse('teacher_list'))
        teacher = Teacher.objects.get(email='new@example.com')
        self.assertEqual(teacher.middle_name, 'Santos')
        self.assertContains(self.client.get(reverse('teacher_list')), '<td>Santos</td>')

    def test_update_saves_middle_name(self):
        response = self.client.post(
            reverse('teacher_update', args=[self.teacher.pk]),
            self.teacher_data(
                teacher_id=self.teacher.teacher_id, email=self.teacher.email,
                middle_name='Reyes',
            ),
        )
        self.assertRedirects(response, reverse('teacher_list'))
        self.teacher.refresh_from_db()
        self.assertEqual(self.teacher.middle_name, 'Reyes')

    def test_middle_name_can_be_cleared(self):
        self.teacher.middle_name = 'Reyes'
        self.teacher.save(update_fields=['middle_name'])
        response = self.client.post(
            reverse('teacher_update', args=[self.teacher.pk]),
            self.teacher_data(
                teacher_id=self.teacher.teacher_id, email=self.teacher.email,
                middle_name='',
            ),
        )
        self.assertRedirects(response, reverse('teacher_list'))
        self.teacher.refresh_from_db()
        self.assertEqual(self.teacher.middle_name, '')

    def test_search_matches_middle_name(self):
        self.teacher.middle_name = 'Reyes'
        self.teacher.save(update_fields=['middle_name'])
        Teacher.objects.create(
            teacher_id='TC-002', first_name='Other', last_name='Teacher',
            email='other@example.com', department='IT',
        )
        response = self.client.get(reverse('teacher_list'), {'q': 'reyes'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['result_count'], 1)
        self.assertEqual(
            [teacher.pk for teacher in response.context['teachers']], [self.teacher.pk],
        )

    def test_teacher_id_is_required(self):
        response = self.client.post(
            reverse('teacher_create'), self.teacher_data(teacher_id=''),
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn('teacher_id', response.context['form'].errors)
        self.assertEqual(Teacher.objects.count(), 1)

    def test_duplicate_teacher_id_shows_a_form_error(self):
        response = self.client.post(
            reverse('teacher_create'), self.teacher_data(teacher_id='TC-010'),
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn('teacher_id', response.context['form'].errors)
        self.assertEqual(Teacher.objects.count(), 1)

    def test_update_changes_teacher_id_without_changing_primary_key(self):
        response = self.client.post(
            reverse('teacher_update', args=[self.teacher.pk]),
            self.teacher_data(teacher_id='TC-002', email=self.teacher.email),
        )
        self.assertRedirects(response, reverse('teacher_list'))
        self.teacher.refresh_from_db()
        self.assertEqual(self.teacher.teacher_id, 'TC-002')
        self.assertEqual(Teacher.objects.count(), 1)

    def test_update_accepts_the_existing_teacher_id(self):
        response = self.client.post(
            reverse('teacher_update', args=[self.teacher.pk]),
            self.teacher_data(teacher_id=self.teacher.teacher_id, email=self.teacher.email),
        )
        self.assertRedirects(response, reverse('teacher_list'))
        self.teacher.refresh_from_db()
        self.assertEqual(self.teacher.teacher_id, 'TC-010')

    def test_list_sorts_by_teacher_id(self):
        Teacher.objects.create(
            teacher_id='TC-002', first_name='Zoe', last_name='Zulu',
            email='zoe@example.com', department='IT',
        )
        response = self.client.get(reverse('teacher_list'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [teacher.teacher_id for teacher in response.context['teachers']],
            ['TC-002', 'TC-010'],
        )
