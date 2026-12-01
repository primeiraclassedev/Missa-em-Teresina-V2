from django.contrib.sitemaps import Sitemap
from django.urls import reverse


class StaticViewSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.7
    protocol = "https"

    def items(self):
        return [
            "home",
            "listar_igrejas",
            "mapa_igrejas",
            "sobre",
            "contato",
            "listar_missas",
            "liturgia",
            "santo_do_dia",
            "listar_sacerdotes",
            "exame_consciencia",
            "confissoes",
            "ultimas_noticias",
            "celebracoes",
            "listar_oracoes",
        ]

    def location(self, item):
        return reverse(item)