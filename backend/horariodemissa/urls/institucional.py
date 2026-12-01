from django.urls import path
from igreja import views

urlpatterns = [
    path("", views.home, name="home"),
    path("quem-somos/", views.quem_somos, name="sobre"),
    path("contato/", views.contato, name="contato"),
    path("retiro-efata/", views.retiro_efata, name="retiro-efata"),
    path("noticias/", views.ultimas_noticias, name="ultimas_noticias"),
    path("noticias/<int:id>/", views.detalhe_noticia, name="detalhe_noticia"),
]