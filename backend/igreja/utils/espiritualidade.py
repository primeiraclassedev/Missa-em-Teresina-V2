import json
from functools import lru_cache
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from django.contrib.staticfiles import finders
from django.http import Http404

FATIMA_BASE_URL = "https://www.fatima.com.br"
ORACOES_JSON_STATIC_PATH = "data/oracoes.json"


def limpar_html_santo(container):
    """Remove tags perigosas e mantém apenas HTML simples para exibição."""
    tags_remover = ["script", "style", "iframe", "object", "embed", "link"]

    for tag in container.find_all(tags_remover):
        tag.decompose()

    tags_permitidas = {
        "p",
        "br",
        "strong",
        "b",
        "em",
        "i",
        "u",
        "ul",
        "ol",
        "li",
        "blockquote",
        "h2",
        "h3",
    }

    for tag in container.find_all(True):
        if tag.name not in tags_permitidas:
            tag.unwrap()
        else:
            tag.attrs = {}

    return container.decode_contents()


def buscar_santo_do_dia(data_str):
    """
    Busca e organiza as informações do Santo do Dia no site fatima.com.br.
    Exemplo de data_str: 2026-07-28
    """
    url = f"{FATIMA_BASE_URL}/santo-do-dia/{data_str}"
    headers = {"User-Agent": "Mozilla/5.0 Django App"}

    try:
        response = requests.get(url, headers=headers, timeout=10)

        if response.status_code == 404:
            raise Http404("Santo do Dia não encontrado para esta data.")

        response.raise_for_status()
    except requests.exceptions.RequestException:
        raise Http404("Não foi possível carregar o Santo do Dia.")

    response.encoding = response.apparent_encoding or "utf-8"
    soup = BeautifulSoup(response.text, "html.parser")

    titulo_tag = soup.select_one(".introducao-geral .titulo")
    conteudo_tag = soup.select_one(".noticiaAtivo .propNoti")

    if not titulo_tag or not conteudo_tag:
        raise Http404("As informações do Santo do Dia não foram encontradas.")

    titulo = titulo_tag.get_text(" ", strip=True)

    imagem_url = None
    imagem_alt = titulo
    imagem_tag = conteudo_tag.find("img")

    if imagem_tag:
        src = imagem_tag.get("src")
        if src:
            imagem_url = urljoin(FATIMA_BASE_URL, src)

        imagem_alt = imagem_tag.get("alt") or titulo
        imagem_tag.decompose()

    conteudo_html = limpar_html_santo(conteudo_tag)

    nome_santo = titulo
    if "-" in titulo:
        nome_santo = titulo.split("-", 1)[1].strip()

    return {
        "titulo": titulo,
        "nome": nome_santo,
        "data": data_str,
        "imagem_url": imagem_url,
        "imagem_alt": imagem_alt,
        "conteudo_html": conteudo_html,
        "fonte_url": url,
    }


@lru_cache(maxsize=1)
def carregar_oracoes():
    """Carrega o arquivo oracoes.json de dentro da pasta static/data."""
    caminho = finders.find(ORACOES_JSON_STATIC_PATH)

    if not caminho:
        raise FileNotFoundError(
            f"Arquivo {ORACOES_JSON_STATIC_PATH} não encontrado na pasta static."
        )

    with open(caminho, "r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    return dados.get("oracoes", [])