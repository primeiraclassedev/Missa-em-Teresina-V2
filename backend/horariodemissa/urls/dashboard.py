from django.urls import path
from igreja import views

urlpatterns = [
    # Autenticação e cadastro administrativo
    path("login/", views.login_superusuario, name="login_superusuario"),
    path("logout/", views.logout_superusuario, name="logout_superusuario"),
    path("adm/cadastrar-usuario/", views.cadastrar_usuario, name="cadastrar_usuario"),

    # Painel geral e contatos
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dashboard/contatos/", views.listar_contatos, name="contatos_dashboard"),

    # CRUD de Igrejas
    path("dashboard/igrejas/", views.listar_igrejas, name="igrejas_dashboard"),
    path("dashboard/igrejas/cadastrar/", views.cadastrar_igreja, name="cadastrar_igreja"),
    path("dashboard/igrejas/<slug:slug>/editar/", views.editar_igreja, name="editar_igreja"),
    path("dashboard/igrejas/<slug:slug>/excluir/", views.excluir_igreja, name="excluir_igreja"),

    # CRUD de Celebrações
    path("dashboard/celebracoes/", views.listar_celebracoes, name="celebracoes_dashboard"),
    path("dashboard/celebracoes/cadastrar/", views.cadastrar_celebracao, name="cadastrar_celebracao"),
    path("dashboard/celebracoes/<int:pk>/editar/", views.editar_celebracao, name="editar_celebracao"),
    path("dashboard/celebracoes/<int:pk>/excluir/", views.excluir_celebracao, name="excluir_celebracao"),
]