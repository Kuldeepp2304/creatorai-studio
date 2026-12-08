from django.db import migrations


def seed_platforms(apps, schema_editor):
    SocialPlatform = apps.get_model("creator_profiles", "SocialPlatform")
    defaults = [
        {"name": "YouTube", "slug": "youtube", "icon_class": "bi-youtube", "brand_color": "#FF0000"},
        {"name": "Instagram", "slug": "instagram", "icon_class": "bi-instagram", "brand_color": "#E4405F"},
        {"name": "Facebook", "slug": "facebook", "icon_class": "bi-facebook", "brand_color": "#1877F2"},
    ]
    for item in defaults:
        SocialPlatform.objects.get_or_create(
            slug=item["slug"],
            defaults={
                "name": item["name"],
                "icon_class": item["icon_class"],
                "brand_color": item["brand_color"],
                "is_active": True,
            },
        )


def unseed_platforms(apps, schema_editor):
    # Safe no-op on reverse to avoid deleting user-linked data
    pass


class Migration(migrations.Migration):
    dependencies = [
        ("creator_profiles", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_platforms, unseed_platforms),
    ]
