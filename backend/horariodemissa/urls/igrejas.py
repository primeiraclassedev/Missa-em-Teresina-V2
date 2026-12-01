from django.urls import path
from igreja import views

urlpatterns = [
    path("igrejas/", views.igrejas, name="listar_igrejas"),
    path("igrejas/<slug:slug>/", views.igreja, name="detalhar_igreja"),
    path("mapa/", views.mapa_igrejas, name="mapa_igrejas"),
    path("sacerdotes/", views.sacerdotes, name="listar_sacerdotes"),
    path("sacerdotes/<slug:slug>/", views.detalhe_clerigo, name="detalhe_clerigo"),
    path("celebracoes/", views.lista_celebracoes, name="celebracoes"),
    path("missas/", views.missas, name="listar_missas"),
    path("missas/hoje/", views.missas_hoje, name="missas_hoje"),
    path("confissoes/", views.confissoes, name="confissoes"),
]