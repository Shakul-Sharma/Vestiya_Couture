from django.contrib import admin
from django.utils.html import format_html
from django.contrib import messages
from .models import Banner
from .services import fetch_github_directory_images, invalidate_banner_cache


@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    list_display = ('title', 'position', 'display_order', 'is_active', 'image_preview', 'updated_at')
    list_editable = ('display_order', 'is_active', 'position')
    list_filter = ('position', 'is_active')
    search_fields = ('title', 'subtitle')
    actions = ['invalidate_cache', 'bulk_import_from_github']

    fieldsets = (
        ('Content', {
            'fields': ('title', 'subtitle', 'cta_text', 'cta_url')
        }),
        ('Images', {
            'fields': ('github_image_url', 'local_image'),
            'description': 'GitHub URL takes precedence. Local image is the fallback.',
        }),
        ('Display', {
            'fields': ('position', 'display_order', 'is_active', 'text_color', 'overlay_opacity')
        }),
    )

    def image_preview(self, obj):
        url = obj.get_image_url()
        return format_html(
            '<img src="{}" style="height:50px;width:100px;object-fit:cover;border-radius:4px;" />',
            url
        )
    image_preview.short_description = 'Preview'

    @admin.action(description='Clear banner Redis cache')
    def invalidate_cache(self, request, queryset):
        invalidate_banner_cache()
        self.message_user(request, "Banner cache cleared.", messages.SUCCESS)

    @admin.action(description='Bulk import images from GitHub (requires GITHUB settings in .env)')
    def bulk_import_from_github(self, request, queryset):
        from django.conf import settings
        # Example: reads from settings.GITHUB_BANNER_REPO = 'owner/repo'
        repo_setting = getattr(settings, 'GITHUB_BANNER_REPO', '')
        if not repo_setting or '/' not in repo_setting:
            self.message_user(
                request,
                "Set GITHUB_BANNER_REPO=owner/repo in your .env to use this action.",
                messages.WARNING
            )
            return

        owner, repo = repo_setting.split('/', 1)
        urls = fetch_github_directory_images(owner, repo)
        created = 0
        for url in urls:
            name = url.split('/')[-1].rsplit('.', 1)[0].replace('-', ' ').replace('_', ' ').title()
            _, was_created = Banner.objects.get_or_create(
                github_image_url=url,
                defaults={'title': name, 'is_active': False}
            )
            if was_created:
                created += 1

        self.message_user(request, f"{created} new banners imported from GitHub ({len(urls)} images found).", messages.SUCCESS)
