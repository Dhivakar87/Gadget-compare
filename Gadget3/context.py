from datetime import timedelta
from django.utils import timezone


def delivery(request):
    d = timezone.localdate() + timedelta(days=3)
    return {'eta': d.strftime('%a, %d %b')}