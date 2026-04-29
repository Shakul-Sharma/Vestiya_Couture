from django.db import models
from django.core.cache import cache


class Banner(models.Model):
    POSITION_CHOICES = [
        ('hero', 'Hero Carousel'),
        ('featured', 'Featured Section'),
        ('promo', 'Promo Strip'),
    ]

    title = models.CharField(max_length=200, blank=True)
    subtitle = models.CharField(max_length=300, blank=True)
    cta_text = models.CharField(max_length=50, blank=True, default='Shop Now', verbose_name='Button Text')
    cta_url = models.CharField(max_length=300, blank=True, verbose_name='Button URL')

    # Primary source: GitHub raw URL
    github_image_url = models.URLField(
        blank=True,
        help_text='Raw GitHub URL e.g. https://raw.githubusercontent.com/user/repo/main/images/banner.jpg'
    )
    # Fallback: local uploaded image
    local_image = models.ImageField(
        upload_to='banners/', null=True, blank=True,
        help_text='Fallback image shown if GitHub URL is unreachable'
    )

    position = models.CharField(max_length=20, choices=POSITION_CHOICES, default='hero')
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    text_color = models.CharField(max_length=7, default='#FFFFFF', help_text='HEX color for overlay text')
    overlay_opacity = models.FloatField(default=0.4, help_text='0.0 to 1.0 — dark overlay strength')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', 'created_at']

    def __str__(self):
        return self.title or f"Banner #{self.pk}"

    def get_image_url(self):
        if self.github_image_url:
            return self.github_image_url
        if self.local_image:
            return self.local_image.url
        return '/static/images/banner-fallback.jpg'

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Invalidate cache on every save so admin changes appear immediately
        cache.delete('active_banners_hero')
        cache.delete('active_banners_featured')
        cache.delete('active_banners_all')

    def delete(self, *args, **kwargs):
        super().delete(*args, **kwargs)
        cache.delete('active_banners_hero')
        cache.delete('active_banners_featured')
        cache.delete('active_banners_all')
