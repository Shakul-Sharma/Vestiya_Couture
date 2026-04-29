from django.http import JsonResponse
from .services import get_active_banners


def banners_api_view(request):
    position = request.GET.get('position')
    banners = get_active_banners(position=position)
    return JsonResponse({'banners': banners})
