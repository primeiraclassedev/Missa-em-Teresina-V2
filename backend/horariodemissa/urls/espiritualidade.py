from django.urls import path, re_path
from igreja import views

urlpatterns = [
    path("oracoes/", views.listar_oracoes, name="listar_oracoes"),
    path("oracoes/<slug:slug>/", views.detalhar_oracao, name="detalhar_oracao"),
    path("exame-de-consciencia-confissao/", views.exame, name="exame_consciencia"),
    path("liturgia/", views.liturgia, name="liturgia"),
    path("santo-do-dia/", views.santo_do_dia, name="santo_do_dia"),
    re_path(
        r"^santo-do-dia/(?P<data>\d{4}-\d{2}-\d{2})/$",
        views.santo_do_dia,
        name="santo_do_dia_data",
    ),
]