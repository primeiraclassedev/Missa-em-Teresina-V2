from django.urls import path

from .apiSantoGuia import (
    AdoracaoListView,
    ClerigoDetailView,
    ConfissaoListView,
    IgrejaCelebracoesListView,
    IgrejaDetailView,
    IgrejaListView,
    IgrejasProximasView,
    ProximasCelebracoesView,
    ContatoCreateAPIView,
    MapaIgrejasAPIView,
    SantoDoDiaAPIView,
    ConfissoesProximasView,
    MissasProximasView,
    AdoracoesProximasView,
    ProximasAdoracoesListView,
    ProximasCelebracoesPalavraListView,
    ProximasConfissoesListView,
    ProximasMissasListView,
    ProximasNovenasListView,
    QuantidadesClassesView
)


app_name = "api"


urlpatterns = [
    # Esta rota precisa ficar antes de <slug:slug>,
    # pois "proximas" também é um slug válido.
    path(
        "igrejas/proximas/",
        IgrejasProximasView.as_view(),
        name="igrejas-proximas",
    ),

    path(
        "igrejas/",
        IgrejaListView.as_view(),
        name="igreja-list",
    ),

    path(
        "igrejas/<slug:slug>/celebracoes/",
        IgrejaCelebracoesListView.as_view(),
        name="igreja-celebracoes",
    ),

    path(
        "igrejas/<slug:slug>/",
        IgrejaDetailView.as_view(),
        name="igreja-detail",
    ),

    path(
        "clerigos/<slug:slug>/",
        ClerigoDetailView.as_view(),
        name="clerigo-detail",
    ),

    path(
        "celebracoes/proximas/",
        ProximasCelebracoesView.as_view(),
        name="celebracoes-proximas",
    ),
    path(
        "celebracoes/proximas/missas/",
        MissasProximasView.as_view(),
        name="missas-proximas",
    ),
    path(
        "celebracoes/proximas/confissoes/",
        ConfissoesProximasView.as_view(),
        name="confissoes-proximas",
    ),
    path(
        "celebracoes/proximas/adoracoes/",
        AdoracoesProximasView.as_view(),
        name="adoracoes-proximas",
    ),

    path(
        "adoracoes/",
        AdoracaoListView.as_view(),
        name="adoracao-list",
    ),

    path(
        "confissoes/",
        ConfissaoListView.as_view(),
        name="confissao-list",
    ),

    path(
        "contatos/",
        ContatoCreateAPIView.as_view(),
        name="criar-contato",
    ),
    path(
        "mapa/",
        MapaIgrejasAPIView.as_view(),
        name="api-mapa-igrejas",
    ),
    path(
        "santo-do-dia/",
        SantoDoDiaAPIView.as_view(),
        name="api_santo_do_dia_hoje",
    ),
    path(
        "santo-do-dia/<str:data>/",
        SantoDoDiaAPIView.as_view(),
        name="api_santo_do_dia",
    ),  

    path(
        "celebracoes/missas/proximas/",
        ProximasMissasListView.as_view(),
        name="lista-proximas-missas",
    ),

    path(
        "celebracoes/confissoes/proximas/",
        ProximasConfissoesListView.as_view(),
        name="lista-proximas-confissoes",
    ),

    path(
        "celebracoes/adoracoes/proximas/",
        ProximasAdoracoesListView.as_view(),
        name="lista-proximas-adoracoes",
    ),

    path(
        "celebracoes/palavra/proximas/",
        ProximasCelebracoesPalavraListView.as_view(),
        name="lista-proximas-celebracoes-palavra",
    ),

    path(
        "celebracoes/novenas/proximas/",
        ProximasNovenasListView.as_view(),
        name="lista-proximas-novenas",
    ),
    path(
        "quantidades/", 
        QuantidadesClassesView.as_view(), 
        name="quantidades-classes"
    ),  

]