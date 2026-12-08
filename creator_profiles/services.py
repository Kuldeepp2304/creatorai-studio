from .models import SocialPlatform

DEFAULT_PLATFORMS = [
    {"name": "YouTube", "slug": "youtube", "icon_class": "bi-youtube", "brand_color": "#FF0000"},
    {"name": "Instagram", "slug": "instagram", "icon_class": "bi-instagram", "brand_color": "#E4405F"},
    {"name": "Facebook", "slug": "facebook", "icon_class": "bi-facebook", "brand_color": "#1877F2"},
]


def ensure_default_platforms():
    """Ensure YouTube, Instagram, and Facebook exist in SocialPlatform."""
    platforms = []
    for item in DEFAULT_PLATFORMS:
        obj, _ = SocialPlatform.objects.get_or_create(
            slug=item["slug"],
            defaults={
                "name": item["name"],
                "icon_class": item["icon_class"],
                "brand_color": item["brand_color"],
                "is_active": True,
            },
        )
        platforms.append(obj)
    return platforms
