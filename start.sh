#!/usr/bin/env bash
set -o errexit

exec gunicorn --chdir student_information_system \
    student_information_system.wsgi:application \
    --bind "0.0.0.0:${PORT:-8000}" \
    --workers 2 --timeout 60 --access-logfile - --error-logfile -
