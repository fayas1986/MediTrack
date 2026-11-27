from .models import ActivityLog


def log_activity(event_type, title, description='', user=None):
    actor = user if (user is not None and getattr(user, 'is_authenticated', False)) else None
    return ActivityLog.objects.create(
        event_type=event_type,
        title=title,
        description=description[:255] if description else '',
        actor=actor,
    )
