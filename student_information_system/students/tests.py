import json
import os
import subprocess
import sys

from django.conf import settings
from django.test import SimpleTestCase, TestCase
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


class DeploymentSettingsTests(SimpleTestCase):
    def load_settings(self, **variables):
        environment = os.environ.copy()
        for name in (
            'RENDER', 'RENDER_EXTERNAL_HOSTNAME', 'DATABASE_URL', 'DJANGO_SECRET_KEY',
            'DJANGO_DEBUG', 'DJANGO_ALLOWED_HOSTS', 'DJANGO_CSRF_TRUSTED_ORIGINS',
        ):
            environment.pop(name, None)
        environment.update(variables)
        script = (
            'import json; from student_information_system import settings as s; '
            'print(json.dumps(dict(debug=s.DEBUG, aliases=list(s.DATABASES), '
            'routers=s.DATABASE_ROUTERS, hosts=s.ALLOWED_HOSTS, '
            'csrf_origins=s.CSRF_TRUSTED_ORIGINS, '
            'secure_cookies=s.SESSION_COOKIE_SECURE and s.CSRF_COOKIE_SECURE)))'
        )
        return subprocess.run(
            [sys.executable, '-c', script], cwd=settings.BASE_DIR, env=environment,
            capture_output=True, text=True, timeout=30,
        )

    def test_local_settings_keep_separate_databases(self):
        result = self.load_settings()
        self.assertEqual(result.returncode, 0, result.stderr)
        config = json.loads(result.stdout)
        self.assertEqual(config['aliases'], ['default', 'teachers'])
        self.assertTrue(config['debug'])
        self.assertTrue(config['routers'])

    def test_render_uses_one_database_and_secure_settings(self):
        result = self.load_settings(
            RENDER='true', RENDER_EXTERNAL_HOSTNAME='sjd-test.onrender.com',
            DATABASE_URL='postgresql://demo:example@db.invalid:5432/sjd',
            DJANGO_SECRET_KEY='test-only-secret-for-isolated-settings-validation-123456789',
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        config = json.loads(result.stdout)
        self.assertEqual(config['aliases'], ['default'])
        self.assertEqual(config['routers'], [])
        self.assertFalse(config['debug'])
        self.assertTrue(config['secure_cookies'])
        self.assertEqual(config['hosts'], ['sjd-test.onrender.com'])
        self.assertIn('https://sjd-test.onrender.com', config['csrf_origins'])

    def test_render_requires_a_secret_key(self):
        result = self.load_settings(
            RENDER='true', DATABASE_URL='postgresql://demo:example@db.invalid:5432/sjd',
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Set DJANGO_SECRET_KEY', result.stderr)

    def test_render_requires_a_database_url(self):
        result = self.load_settings(
            RENDER='true',
            DJANGO_SECRET_KEY='test-only-secret-for-isolated-settings-validation-123456789',
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Set DATABASE_URL', result.stderr)
