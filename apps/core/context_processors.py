from django.conf import settings

NAV_ITEMS = [
    {"label": "Home", "url_name": "core:home", "match": "/"},
    {"label": "About", "url_name": "core:about", "match": "/about"},
    {"label": "Leadership", "url_name": "leadership:list", "match": "/leadership"},
    {"label": "ELCOM", "url_name": "elcom:index", "match": "/elcom"},
    {"label": "News", "url_name": "announcements:list", "match": "/news"},
    {"label": "Events", "url_name": "events:list", "match": "/events"},
    {"label": "Membership", "url_name": "membership:index", "match": "/membership"},
    {"label": "Contact", "url_name": "contact:index", "match": "/contact"},
]


def site_settings(request):
    path = request.path
    nav = []
    for item in NAV_ITEMS:
        active = path == "/" if item["match"] == "/" else path.startswith(item["match"])
        nav.append({**item, "active": active})
    socials = {k: v for k, v in settings.SOCIAL_LINKS.items() if v}
    return {
        "CONTACT_PHONE": settings.CONTACT_PHONE,
        "CONTACT_EMAIL": settings.CONTACT_EMAIL,
        "CONTACT_ADDRESS": settings.CONTACT_ADDRESS,
        "SOCIAL_LINKS": socials,
        "SITE_NAME": settings.SITE_NAME,
        "SITE_FULL_NAME": settings.SITE_FULL_NAME,
        "SITE_TAGLINE": settings.SITE_TAGLINE,
        "NAV_ITEMS": nav,
    }
