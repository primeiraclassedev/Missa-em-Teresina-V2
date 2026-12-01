import html
import unicodedata

from django.utils.html import strip_tags


def converter_para_float(valor):
    try:
        return float(str(valor).replace(",", "."))
    except (TypeError, ValueError):
        return None


def limpar_html(valor):
    """Remove tags HTML e converte entidades HTML."""
    if not valor:
        return ""

    return html.unescape(strip_tags(valor)).strip()


def normalizar_texto(valor):
    valor = str(valor or "").strip().lower()
    valor = unicodedata.normalize("NFKD", valor)
    valor = "".join(c for c in valor if not unicodedata.combining(c))
    valor = valor.replace("-", " ")

    return " ".join(valor.split())


def _limpa_texto(texto: str) -> str:
    return " ".join((texto or "").replace("\xa0", " ").split()).strip()