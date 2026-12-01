from django.templatetags.static import static
from django.utils.html import strip_tags
from django.utils.text import Truncator

SITE_NAME = "Missa em Teresina"
SITE_DOMAIN = "https://missaemteresina.com.br"

DEFAULT_TITLE = "Missa em Teresina - Encontre sua celebração"

DEFAULT_DESCRIPTION = (
    "Encontre horários de missas, celebrações, confissões e igrejas próximas "
    "a você em Teresina. Navegue pelo mapa de comunidades e lista de sacerdotes."
)

DEFAULT_KEYWORDS = (
    "missa, teresina, horário de missa, igreja, igreja católica, celebração, "
    "mapa de igrejas, missas próximas, missa em teresina, arquidiocese de teresina, igreja de teresina"
)

DEFAULT_LOGO_PATH = "img/logo/logo_1200x630.png"


def clean_text(value):
    """
    Remove HTML, espaços duplicados e garante texto limpo para as meta tags.
    """
    if not value:
        return ""

    value = strip_tags(str(value))
    value = " ".join(value.split())

    return value


def truncate_text(value, chars=160):
    """
    Limita o tamanho do texto para evitar titles e descriptions muito grandes.
    """
    value = clean_text(value)
    return Truncator(value).chars(chars)


def absolute_url(request, path_or_url):
    """
    Converte caminho relativo em URL absoluta.
    Exemplo:
    /media/igrejas/foto.jpg
    vira:
    https://missaemteresina.com.br/media/igrejas/foto.jpg
    """
    if not path_or_url:
        return None

    path_or_url = str(path_or_url).strip()

    if path_or_url.startswith("http://") or path_or_url.startswith("https://"):
        return path_or_url

    return request.build_absolute_uri(path_or_url)


def image_to_absolute_url(request, image):
    """
    Aceita tanto ImageField/FileField quanto string com caminho ou URL.
    """
    if not image:
        return None

    try:
        image_url = image.url
    except (AttributeError, ValueError):
        image_url = str(image)

    return absolute_url(request, image_url)


def get_default_seo(request):
    """
    SEO padrão usado quando a página não enviar informações personalizadas.
    """
    logo_url = request.build_absolute_uri(static(DEFAULT_LOGO_PATH))
    current_url = request.build_absolute_uri(request.path)

    return {
        # Tags básicas
        "title": DEFAULT_TITLE,
        "description": DEFAULT_DESCRIPTION,
        "keywords": DEFAULT_KEYWORDS,
        "canonical_url": current_url,
        # Open Graph
        "og_type": "website",
        "site_name": SITE_NAME,
        "og_title": DEFAULT_TITLE,
        "og_description": DEFAULT_DESCRIPTION,
        "og_image": logo_url,
        "og_url": current_url,
        "og_locale": "pt_BR",
        # Twitter/X
        "twitter_card": "summary_large_image",
        "twitter_title": DEFAULT_TITLE,
        "twitter_description": DEFAULT_DESCRIPTION,
        "twitter_image": logo_url,
    }


def build_seo(
    request,
    title=None,
    description=None,
    keywords=None,
    canonical_url=None,
    image=None,
    og_type=None,
    og_title=None,
    og_description=None,
    twitter_title=None,
    twitter_description=None,
):
    """
    Monta o SEO personalizado de cada página.

    Use nas Views assim:

    seo = build_seo(
        request,
        title="Nome da Igreja - Missa em Teresina",
        description="Veja os horários de missa desta igreja em Teresina.",
        image=igreja.imagem,
    )
    """

    seo = get_default_seo(request)

    # Title
    if title:
        seo["title"] = truncate_text(title, 70)

    # Description
    if description:
        seo["description"] = truncate_text(description, 160)

    # Keywords
    if keywords:
        seo["keywords"] = clean_text(keywords)

    # Canonical URL
    if canonical_url:
        seo["canonical_url"] = absolute_url(request, canonical_url)
    else:
        seo["canonical_url"] = request.build_absolute_uri(request.path)

    # Open Graph URL sempre acompanha a canonical
    seo["og_url"] = seo["canonical_url"]

    # Tipo da página
    if og_type:
        seo["og_type"] = clean_text(og_type)

    # Open Graph title
    if og_title:
        seo["og_title"] = truncate_text(og_title, 95)
    else:
        seo["og_title"] = seo["title"]

    # Open Graph description
    if og_description:
        seo["og_description"] = truncate_text(og_description, 200)
    else:
        seo["og_description"] = seo["description"]

    # Twitter title
    if twitter_title:
        seo["twitter_title"] = truncate_text(twitter_title, 70)
    else:
        seo["twitter_title"] = seo["og_title"]

    # Twitter description
    if twitter_description:
        seo["twitter_description"] = truncate_text(twitter_description, 200)
    else:
        seo["twitter_description"] = seo["og_description"]

    # Imagem principal
    if image:
        image_url = image_to_absolute_url(request, image)

        if image_url:
            seo["og_image"] = image_url
            seo["twitter_image"] = image_url

    return seo
