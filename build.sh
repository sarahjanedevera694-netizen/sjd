#!/usr/bin/env bash
set -o errexit

python -m pip install -r requirements.txt
python student_information_system/manage.py collectstatic --noinput
python student_information_system/manage.py migrate --noinput
