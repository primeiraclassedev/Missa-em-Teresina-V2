import requests
from django.http import Http404
from django.shortcuts import render
from django.utils.text import Truncator

from ..seo import build_seo
from ..utils import limpar_html, tratar_noticia

WP_API_BASE_URL = "https://arquidiocesedeteresina.org.br/wp-json/wp/v2"


def ultimas_noticias(request):
    """Lista as 12 últimas notícias publicadas no site da Arquidiocese de Teresina."""
    url = f"{WP_API_BASE_URL}/posts"
    params = {
        "per_page": 12,
        "orderby": "date",
        "order": "desc",
        "_embed": "true",
    }
    headers = {"User-Agent": "Mozilla/5.0 Django App"}

    noticias = []
    erro = None

    seo = build_seo(
        request,
        title="Notícias da Arquidiocese - Missa em Teresina",
        description="Confira as últimas notícias da Arquidiocese de Teresina, informações sobre eventos, celebrações e atividades da comunidade católica.",
        keywords="arquidiocese de teresina, noticias, igreja em teresina, paróquias em teresina, clero de teresina",
        canonical_url="/noticias/",
        og_type="website",
    )

    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        dados = response.json()
        noticias = [tratar_noticia(item) for item in dados]
    except requests.exceptions.RequestException:
        erro = "Não foi possível carregar as noticias no momento."

    context = {
        "noticias": noticias,
        "erro": erro,
        "seo": seo,
    }

    return render(request, "public/noticias.html", context)


def detalhe_noticia(request, id):
    """Exibe os detalhes de uma notícia específica recebendo o ID como parâmetro."""
    url = f"{WP_API_BASE_URL}/posts/{id}"
    params = {"_embed": "true"}
    headers = {"User-Agent": "Mozilla/5.0 Django App"}

    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)

        if response.status_code == 404:
            raise Http404("Notícia não encontrada.")

        response.raise_for_status()
        dados = response.json()
        noticia = tratar_noticia(dados)

        titulo_limpo = limpar_html(noticia.get("titulo"))
        resumo_limpo = limpar_html(noticia.get("resumo"))

        seo_description = (
            Truncator(resumo_limpo).chars(160)
            if resumo_limpo
            else "Confira as últimas notícias da Arquidiocese de Teresina, informações sobre eventos, celebrações e atividades da comunidade católica."
        )

        seo = build_seo(
            request,
            title=f"{titulo_limpo} - Missa em Teresina",
            description=seo_description,
            keywords="notícia em Teresina, padres de Teresina, igrejas em Teresina, paróquias em Teresina, clero de Teresina, Arquidiocese de Teresina",
            canonical_url=f"/noticias/{noticia.get('id')}/",
            image=noticia.get("imagem"),
            og_type="article",
        )
    except Http404:
        raise
    except requests.exceptions.RequestException as erro:
        raise Http404("Não foi possível carregar esta notícia.") from erro
    except ValueError as erro:
        raise Http404("Resposta inválida ao carregar esta notícia.") from erro

    context = {
        "noticia": noticia,
        "seo": seo,
    }

    return render(request, "public/noticia.html", context)