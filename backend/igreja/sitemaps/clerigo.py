from django.contrib.sitemaps import Sitemap
from ..models import Clerigo


class ClerigoSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.8
    protocol = "https"

    def items(self):
        return (
            Clerigo.objects
            .filter(slug__isnull=False)
            .exclude(slug="")
            .order_by("nome")
        )

    def location(self, obj):
        return obj.get_absolute_url()