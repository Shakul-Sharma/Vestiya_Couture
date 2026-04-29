from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('banners', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='banner',
            name='subtitle',
            field=models.CharField(blank=True, max_length=300),
        ),
        migrations.AddField(
            model_name='banner',
            name='cta_text',
            field=models.CharField(blank=True, default='Shop Now', max_length=50, verbose_name='Button Text'),
        ),
        migrations.AddField(
            model_name='banner',
            name='cta_url',
            field=models.CharField(blank=True, max_length=300, verbose_name='Button URL'),
        ),
        migrations.AddField(
            model_name='banner',
            name='updated_at',
            field=models.DateTimeField(auto_now=True),
        ),
        migrations.RemoveField(
            model_name='banner',
            name='link_url',
        ),
        migrations.AlterField(
            model_name='banner',
            name='position',
            field=models.CharField(
                choices=[
                    ('hero', 'Hero Carousel'),
                    ('featured', 'Featured Section'),
                    ('promo', 'Promo Strip'),
                ],
                default='hero',
                max_length=20,
            ),
        ),
    ]
