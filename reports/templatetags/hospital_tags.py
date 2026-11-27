from django import template
from django.utils import timezone

register = template.Library()


@register.filter
def short_timesince(value):
    if not value:
        return ''
    now = timezone.now()
    if timezone.is_naive(value):
        value = timezone.make_aware(value, timezone.get_current_timezone())
    delta = now - value
    seconds = int(max(delta.total_seconds(), 0))
    if seconds < 60:
        return 'Just now'
    minutes = seconds // 60
    if minutes < 60:
        return f'{minutes} min ago' if minutes == 1 else f'{minutes} mins ago'
    hours = minutes // 60
    if hours < 24:
        return f'{hours} hr ago' if hours == 1 else f'{hours} hrs ago'
    days = hours // 24
    if days < 30:
        return f'{days} day ago' if days == 1 else f'{days} days ago'
    return value.strftime('%d-%m-%Y')
