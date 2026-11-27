"""
WSGI config for hospital_project project.

Exposes both ``application`` (standard WSGI / Gunicorn) and ``app`` (Vercel Python runtime).
"""

import os
from pathlib import Path
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hospital_project.settings')

application = get_wsgi_application()

# On Vercel serverless cold starts, ensure database schema and demo data exist
if os.environ.get('VERCEL', '').lower() in ('1', 'true', 'yes'):
    _has_external_db = bool(os.environ.get('DATABASE_URL', '').strip())
    _needs_ephemeral_init = (not _has_external_db) and not Path('/tmp/db.sqlite3').exists()
    _auto_migrate = os.environ.get('AUTO_MIGRATE', 'false' if _has_external_db else 'true').lower() in ('1', 'true', 'yes')
    if _needs_ephemeral_init or _auto_migrate:
        try:
            from django.core.management import call_command
            call_command('migrate', interactive=False, verbosity=0)
            if os.environ.get('SEED_DEMO_DATA', 'true').lower() in ('1', 'true', 'yes'):
                call_command('seed_demo_data', verbosity=0)
        except Exception:
            pass

app = application
