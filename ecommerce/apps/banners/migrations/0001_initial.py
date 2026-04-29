from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Banner',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=200)),
                ('github_image_url', models.URLField(blank=True, max_length=500)),
                ('local_image', models.ImageField(blank=True, null=True, upload_to='banners/')),
                ('link_url', models.URLField(blank=True)),
                ('position', models.CharField(
                    choices=[
                        ('hero', 'Hero Slider'),
                        ('promo', 'Promotional Banner'),
                        ('category', 'Category Banner'),
                    ],
                    default='hero',
                    max_length=20,
                )),
                ('display_order', models.PositiveIntegerField(default=0)),
                ('is_active', models.BooleanField(default=True)),
                ('text_color', models.CharField(default='#ffffff', max_length=7)),
                ('overlay_opacity', models.FloatField(default=0.3)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={
                'ordering': ['display_order'],
            },
        ),
    ]
