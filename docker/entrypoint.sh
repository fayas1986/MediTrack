#!/bin/sh
set -e

mkdir -p "$(dirname "${SQLITE_PATH:-/app/data/db.sqlite3}")"

echo "Applying database migrations..."
python manage.py migrate --noinput

if [ "${SEED_DEMO_DATA:-true}" = "true" ]; then
    echo "Ensuring demo dataset is seeded..."
    python manage.py seed_demo_data
fi

echo "Starting Hospital Management (MediTrack) on 0.0.0.0:8000..."
exec gunicorn hospital_project.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers "${GUNICORN_WORKERS:-3}" \
    --timeout 120 \
    --access-logfile - \
    --error-logfile -
