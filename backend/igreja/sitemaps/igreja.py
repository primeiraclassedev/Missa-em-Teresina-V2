from django.contrib.sitemaps import Sitemap
from ..models import Igreja


class IgrejaSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.8
    protocol = "https"

    def items(self):
        return (
            Igreja.objects
            .filter(
                aberta_ao_publico=True,
                slug__isnull=False,
            )
            .exclude(slug="")
            .order_by("nome")
        )

    def location(self, obj):
        return obj.get_absolute_url()