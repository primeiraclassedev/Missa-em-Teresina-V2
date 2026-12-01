from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

from . import dashboard, espiritualidade, igrejas, institucional, seo_pwa

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("igreja.urls_api")),
    *seo_pwa.urlpatterns,
    *institucional.urlpatterns,
    *igrejas.urlpatterns,
    *espiritualidade.urlpatterns,
    *dashboard.urlpatterns,
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
else:
    urlpatterns += [
        re_path(r"^static/(?P<path>.*)$", serve, {"document_root": settings.STATIC_ROOT}),
        re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
    ]