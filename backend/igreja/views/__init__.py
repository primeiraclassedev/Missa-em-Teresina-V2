from .admin_dashboard import (
    cadastrar_celebracao,
    cadastrar_igreja,
    cadastrar_usuario,
    dashboard,
    editar_celebracao,
    editar_igreja,
    excluir_celebracao,
    excluir_igreja,
    listar_celebracoes,
    listar_contatos,
    listar_igrejas,
    login_superusuario,
    logout_superusuario,
)
from .api import (
    IgrejaListView,
    igreja_celebracoes_detail,
    igrejas_proximas,
)
from .celebracoes import (
    confissoes,
    lista_celebracoes,
    missas,
    missas_hoje,
)
from .espiritualidade import (
    detalhar_oracao,
    exame,
    listar_oracoes,
    liturgia,
    santo_do_dia,
)
from .igrejas import (
    igreja,
    igrejas,
    mapa_igrejas,
)
from .institucional import (
    contato,
    home,
    quem_somos,
    retiro_efata,
    robots_txt,
)
from .noticias import (
    detalhe_noticia,
    ultimas_noticias,
)
from .sacerdotes import (
    detalhe_clerigo,
    sacerdotes,
)

__all__ = [
    # Admin & Dashboard
    "login_superusuario",
    "logout_superusuario",
    "cadastrar_usuario",
    "dashboard",
    "listar_contatos",
    "listar_igrejas",
    "cadastrar_igreja",
    "editar_igreja",
    "excluir_igreja",
    "listar_celebracoes",
    "cadastrar_celebracao",
    "editar_celebracao",
    "excluir_celebracao",
    # API
    "igrejas_proximas",
    "igreja_celebracoes_detail",
    "IgrejaListView",
    # Celebrações
    "confissoes",
    "lista_celebracoes",
    "missas",
    "missas_hoje",
    # Espiritualidade
    "detalhar_oracao",
    "exame",
    "listar_oracoes",
    "liturgia",
    "santo_do_dia",
    # Igrejas
    "igreja",
    "igrejas",
    "mapa_igrejas",
    # Institucional
    "contato",
    "home",
    "quem_somos",
    "retiro_efata",
    "robots_txt",
    # Notícias
    "detalhe_noticia",
    "ultimas_noticias",
    # Sacerdotes
    "detalhe_clerigo",
    "sacerdotes",
]