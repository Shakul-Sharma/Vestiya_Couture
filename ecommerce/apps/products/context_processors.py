from django.core.cache import cache
from .models import Category


def categories(request):
    cats = cache.get('nav_categories')
    if cats is None:
        cats = list(Category.objects.filter(is_active=True).order_by('order', 'name'))
        cache.set('nav_categories', cats, 3600)
    return {'nav_categories': cats}
