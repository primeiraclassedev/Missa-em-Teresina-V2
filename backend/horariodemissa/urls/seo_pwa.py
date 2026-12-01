from django.contrib.sitemaps.views import sitemap
from django.urls import path
from django.views.decorators.cache import cache_control
from django.views.generic import TemplateView

from igreja import views
from igreja.llms import llms_txt
from igreja.sitemaps import (
    ClerigoSitemap,
    IgrejaSitemap,
    OracaoSitemap,
    StaticViewSitemap,
)

sitemaps = {
    "static": StaticViewSitemap,
    "igrejas": IgrejaSitemap,
    "clerigos": ClerigoSitemap,
    "oracoes": OracaoSitemap,
}

urlpatterns = [
    path("robots.txt", views.robots_txt, name="robots_txt"),
    path("llms.txt", llms_txt, name="llms_txt"),
    path(
        "sitemap.xml",
        sitemap,
        {"sitemaps": sitemaps},
        name="django.contrib.sitemaps.views.sitemap",
    ),
    path(
        "manifest.json",
        TemplateView.as_view(
            template_name="pwa/manifest.json",
            content_type="application/manifest+json",
        ),
        name="manifest",
    ),
    path(
        "service-worker.js",
        cache_control(max_age=0)(
            TemplateView.as_view(
                template_name="pwa/service-worker.js",
                content_type="application/javascript",
            )
        ),
        name="service_worker",
    ),
]