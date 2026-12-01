from datetime import datetime, timedelta
from urllib.parse import urlencode

import requests
from django.core.paginator import Paginator
from django.http import Http404
from django.shortcuts import render
from django.templatetags.static import static
from django.utils import timezone
from django.utils.dateparse import parse_date

from ..seo import build_seo
from ..utils import buscar_santo_do_dia, carregar_oracoes, normalizar_texto


def liturgia(request):
    agora = timezone.localtime()
    data_raw = request.GET.get("data")
    consulta_manual = bool(data_raw)
    base_url = "https://liturgia.up.railway.app/v2/"

    seo = build_seo(
        request,
        title="Liturgia Diária - Missa em Teresina",
        description="Confira as leituras do dia durante as celebrações; acompanhe o Evangelho, as orações e o salmo da liturgia diária em Teresina.",
        keywords="liturgia do dia, liturgia diária, salmo do dia, evangelho do dia, leitura das missas, leitura missa, folheto missa",
        canonical_url="/liturgia/",
        og_type="website",
        image=static("img/logo/liturgia1200x630.png"),
    )

    context = {
        "dados": None,
        "erro": False,
        "seo": seo,
        "mensagem_erro": "",
        "liturgia_antecipada": False,
        "consulta_manual": consulta_manual,
        "data_selecionada": "",
    }

    if consulta_manual:
        data_escolhida = parse_date(data_raw)

        if not data_escolhida:
            context["erro"] = True
            context["mensagem_erro"] = "A data informada é inválida."
            return render(request, "public/liturgia.html", context)

        data_consulta = data_escolhida
        context["data_selecionada"] = data_consulta.isoformat()

        params = {
            "dia": data_consulta.day,
            "mes": data_consulta.month,
            "ano": data_consulta.year,
        }
        url = f"{base_url}?{urlencode(params)}"
    else:
        data_consulta = agora.date()

        if agora.weekday() == 5 and agora.hour >= 15:
            data_consulta = (agora + timedelta(days=1)).date()
            context["liturgia_antecipada"] = True

        context["data_selecionada"] = data_consulta.isoformat()

        if data_consulta == agora.date():
            url = base_url
        else:
            params = {
                "dia": data_consulta.day,
                "mes": data_consulta.month,
                "ano": data_consulta.year,
            }
            url = f"{base_url}?{urlencode(params)}"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        context["dados"] = {
            "data": data.get("data"),
            "titulo": data.get("liturgia"),
            "cor": data.get("cor", "").capitalize(),
            "oracoes": data.get("oracoes", {}),
            "leituras": data.get("leituras", {}),
            "antifonas": data.get("antifonas", {}),
        }
    except (requests.RequestException, ValueError):
        context["erro"] = True
        context["mensagem_erro"] = (
            "Não foi possível carregar a liturgia no momento. "
            "Verifique sua conexão ou tente mais tarde."
        )

    return render(request, "public/liturgia.html", context)


def santo_do_dia(request, data=None):
    data_query = request.GET.get("data")
    canonical_url = f"/santo-do-dia/{data}/"

    seo = build_seo(
        request,
        title="Santo do Dia - Missa em Teresina",
        description="Descubra o Santo do Dia e acompanhe as celebrações católicas em Teresina. Encontre informações sobre a vida dos santos e suas festividades.",
        keywords="santo do dia, santos católicos, celebração religiosa, missa em teresina, mapa de igrejas, horários de missa, igrejas em teresina, paróquias em teresina",
        canonical_url=canonical_url,
        og_type="website",
        image=static("img/logo/santo1200x630.png"),
    )

    if data_query:
        data = data_query

    if data is None:
        data_obj = timezone.localdate()
        data = data_obj.strftime("%Y-%m-%d")
    else:
        try:
            data_obj = datetime.strptime(data, "%Y-%m-%d").date()
        except ValueError:
            context = {
                "erro": True,
                "mensagem_erro": "A data informada é inválida.",
                "santo": None,
                "seo": seo,
                "data_obj": timezone.localdate(),
                "data_selecionada": timezone.localdate().strftime("%Y-%m-%d"),
            }
            return render(request, "public/santo_do_dia.html", context)

    try:
        santo = buscar_santo_do_dia(data)
        context = {
            "erro": False,
            "seo": seo,
            "mensagem_erro": None,
            "santo": santo,
            "data_obj": data_obj,
            "data_selecionada": data,
        }
    except Http404:
        context = {
            "erro": True,
            "mensagem_erro": "Não foi possível carregar o Santo do Dia para a data selecionada.",
            "seo": seo,
            "santo": None,
            "data_obj": data_obj,
            "data_selecionada": data,
        }

    return render(request, "public/santo_dia.html", context)


def exame(request):
    seo = build_seo(
        request,
        title="Exame de Consciência - Missa em Teresina",
        description="Faça seu exame de consciência para se preparar para a confissão. Encontre igrejas, horários e celebrações católicas em Teresina.",
        keywords="exame de consciência, confissão, igrejas em teresina, celebração católica, paróquias em teresina",
        canonical_url="/exame-de-consciencia/",
        og_type="website",
        image=static("img/logo/exame1200x630.png"),
    )

    return render(request, "public/exame_de_consciencia.html", {"seo": seo})


def listar_oracoes(request):
    categoria = request.GET.get("categoria", "").strip()
    page_number = request.GET.get("page")

    oracoes = carregar_oracoes()

    seo = build_seo(
        request,
        title="Orações - Missa em Teresina",
        description="Encontre orações diárias, preces e reflexões católicas em Teresina. Acesse nossa coleção de orações para momentos de fé e devoção.",
        keywords="orações, preces, reflexões católicas, missa em teresina, igrejas em teresina, paróquias em teresina",
        canonical_url="/oracoes/",
        og_type="website",
    )

    categorias = sorted({
        oracao.get("categoria")
        for oracao in oracoes
        if oracao.get("categoria")
    })

    if categoria:
        categoria_normalizada = normalizar_texto(categoria)
        oracoes = [
            oracao
            for oracao in oracoes
            if normalizar_texto(oracao.get("categoria")) == categoria_normalizada
        ]

    paginator = Paginator(oracoes, 9)
    page_obj = paginator.get_page(page_number)

    contexto = {
        "oracoes": page_obj,
        "page_obj": page_obj,
        "paginator": paginator,
        "categorias": categorias,
        "categoria_atual": categoria,
        "seo": seo,
    }

    return render(request, "public/oracoes.html", contexto)


def detalhar_oracao(request, slug):
    oracoes = carregar_oracoes()
    oracao = next(
        (item for item in oracoes if item.get("slug") == slug),
        None,
    )

    if not oracao:
        raise Http404("Oração não encontrada.")

    seo = build_seo(
        request,
        title=f"{oracao.get('titulo', 'Oração')} - Missa em Teresina",
        description="Encontre orações diárias, preces e reflexões católicas em Teresina. Acesse nossa coleção de orações para momentos de fé e devoção.",
        keywords="oraçoes, preces, reflexões católicas, missa em teresina, igrejas em teresina, paróquias em teresina",
        canonical_url=request.path,
        og_type="website",
    )

    contexto = {
        "oracao": oracao,
        "seo": seo,
    }

    return render(request, "public/oracao.html", contexto)