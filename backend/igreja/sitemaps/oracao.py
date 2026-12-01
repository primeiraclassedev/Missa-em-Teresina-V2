from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from ..utils import carregar_oracoes


class OracaoSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.6
    protocol = "https"

    def items(self):
        oracoes = carregar_oracoes()
        return [
            oracao
            for oracao in oracoes
            if oracao.get("slug")
        ]

    def location(self, obj):
        return reverse(
            "detalhar_oracao",
            kwargs={"slug": obj.get("slug")},
        )