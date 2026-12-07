from django.test import TestCase
from django.urls import reverse

from .models import Student


class StudentListTests(TestCase):
    def test_list_sorts_by_student_id(self):
        for student_id, last_name in [('23-SC-0002', 'Alpha'), ('23-SC-0001', 'Zulu')]:
            Student.objects.create(
                student_id=student_id, first_name='Student', last_name=last_name,
                age=20, course='BSIT', email=f'{student_id}@example.com', year_level=1,
            )

        response = self.client.get(reverse('student_list'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [student.student_id for student in response.context['students']],
            ['23-SC-0001', '23-SC-0002'],
        )
