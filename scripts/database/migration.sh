#!/bin/bash
# Run Django migrations for all core apps.
# Resolves the project root automatically regardless of where this is called from.

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( dirname "$( dirname "$SCRIPT_DIR" )" )"
cd "$PROJECT_ROOT"

python manage.py makemigrations infrastructure
python manage.py migrate infrastructure
python manage.py makemigrations marketplace
python manage.py migrate marketplace
python manage.py makemigrations subscriptions
python manage.py migrate subscriptions
python manage.py makemigrations users
python manage.py migrate users

