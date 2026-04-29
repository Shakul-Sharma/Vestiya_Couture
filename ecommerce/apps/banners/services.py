"""
GitHub Banner Service
---------------------
Fetches active banners from the DB and caches them in Redis.
GitHub image URLs are stored directly in the Banner model — no per-request
GitHub API calls are needed. Redis caches the *banner list* DB query.

Cache invalidation happens automatically when a Banner is saved or deleted
(see Banner.save() and Banner.delete() signal hooks in models.py).

Optional: call `fetch_github_directory_images()` to discover images in a
GitHub repo folder and upsert them as Banner records (admin helper).
"""

import logging
import requests
from django.core.cache import cache
from django.conf import settings

logger = logging.getLogger(__name__)

CACHE_TTL = getattr(settings, 'GITHUB_BANNER_CACHE_TTL', 1800)


def get_active_banners(position=None):
    """
    Return active banners from Redis cache, falling back to DB.
    Results are serialised as plain dicts so they're cache-safe.
    """
    cache_key = f"active_banners_{position or 'all'}"
    banners = cache.get(cache_key)

    if banners is None:
        from .models import Banner
        qs = Banner.objects.filter(is_active=True)
        if position:
            qs = qs.filter(position=position)
        banners = list(qs.values(
            'id', 'title', 'subtitle', 'cta_text', 'cta_url',
            'github_image_url', 'local_image', 'position',
            'display_order', 'text_color', 'overlay_opacity',
        ))
        # Resolve image URL for template use
        for b in banners:
            b['image_url'] = _resolve_image_url(b)

        cache.set(cache_key, banners, CACHE_TTL)
        logger.debug("Banners loaded from DB and cached (key=%s, count=%d)", cache_key, len(banners))
    else:
        logger.debug("Banners served from Redis cache (key=%s)", cache_key)

    return banners


def _resolve_image_url(banner_dict):
    """Pick the best available image URL with fallback chain."""
    if banner_dict.get('github_image_url'):
        return banner_dict['github_image_url']
    if banner_dict.get('local_image'):
        return f"/media/{banner_dict['local_image']}"
    return '/static/images/banner-fallback.jpg'


def fetch_github_directory_images(owner, repo, path='images', branch='main'):
    """
    Call GitHub Contents API to list images in a repo directory.
    Returns a list of raw download URLs for .jpg/.jpeg/.png/.webp files.

    This is a utility for the admin to bulk-import banner images.
    Results are cached for CACHE_TTL seconds to respect the GitHub rate limit
    (60 unauthenticated req/hour, 5000 with a token).
    """
    cache_key = f"gh_dir_{owner}_{repo}_{path}_{branch}"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    api_url = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}?ref={branch}"
    headers = {'Accept': 'application/vnd.github+json'}
    token = getattr(settings, 'GITHUB_TOKEN', '')
    if token:
        headers['Authorization'] = f"Bearer {token}"

    try:
        resp = requests.get(api_url, headers=headers, timeout=8)
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as exc:
        logger.warning("GitHub API request failed: %s", exc)
        return []

    image_extensions = {'.jpg', '.jpeg', '.png', '.webp', '.gif'}
    urls = [
        item['download_url']
        for item in data
        if item.get('type') == 'file'
        and any(item['name'].lower().endswith(ext) for ext in image_extensions)
    ]

    cache.set(cache_key, urls, CACHE_TTL)
    return urls


def invalidate_banner_cache():
    """Force-clear all banner cache keys. Call from admin actions if needed."""
    for position in ('hero', 'featured', 'promo', 'all'):
        cache.delete(f"active_banners_{position}")
    logger.info("Banner cache invalidated.")
