from itertools import groupby

from django.core.paginator import Paginator
from django.db.models import Case, IntegerField, Prefetch, Value, When
from django.shortcuts import get_object_or_404, render
from django.templatetags.static import static
from django.views.decorators.http import require_GET

from ..models import Clerigo, Igreja
from ..seo import build_seo
from ..utils import (
    calcular_distancia,
    converter_coordenada,
    converter_para_float,
    formatar_horario,
    obter_descricao_recorrencia,
    obter_tipo_igreja,
    obter_url_maps,
)


def igrejas(request):
    busca = request.GET.get("q", "").strip()

    latitude_usuario = converter_para_float(request.GET.get("lat"))
    longitude_usuario = converter_para_float(request.GET.get("lon"))

    igrejas_qs = Igreja.objects.all()

    seo = build_seo(
        request,
        title="Missa em Teresina - Encontre sua celebração",
        description="Encontre horários de missas, igrejas, confissões e celebrações católicas em Teresina.",
        keywords="missa em teresina, horários de missa, igrejas em teresina, celebração católica, paróquias em teresina",
        canonical_url="/igrejas/",
        og_type="website",
    )

    if busca:
        igrejas_qs = igrejas_qs.filter(nome__icontains=busca)

    igrejas_lista = list(igrejas_qs)

    localizacao_disponivel = (
        latitude_usuario is not None
        and longitude_usuario is not None
    )

    if localizacao_disponivel:
        for igreja_obj in igrejas_lista:
            igreja_obj.distancia_km = calcular_distancia(
                latitude_usuario,
                longitude_usuario,
                igreja_obj.latitude,
                igreja_obj.longitude,
            )

        igrejas_lista.sort(
            key=lambda igreja_obj: (
                igreja_obj.distancia_km is None,
                igreja_obj.distancia_km if igreja_obj.distancia_km is not None else 999999,
                igreja_obj.nome.lower(),
            )
        )
    else:
        igrejas_lista.sort(key=lambda igreja_obj: igreja_obj.nome.lower())

    paginator = Paginator(igrejas_lista, 9)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "busca": busca,
        "latitude_usuario": latitude_usuario,
        "longitude_usuario": longitude_usuario,
        "localizacao_disponivel": localizacao_disponivel,
        "seo": seo,
    }

    return render(request, "public/listar_igrejas.html", context)


def igreja(request, slug):
    igreja_obj = get_object_or_404(
        Igreja.objects.prefetch_related(
            Prefetch(
                "clerigos",
                queryset=Clerigo.objects.all().order_by("nome"),
            )
        ),
        slug=slug,
    )
    clerigos = igreja_obj.clerigos.all()

    seo = build_seo(
        request,
        title=f"{igreja_obj.nome} - Missa em Teresina",
        description=f"Veja horários de missas, endereço, localização e informações da {igreja_obj.nome} em Teresina.",
        keywords=f"{igreja_obj.nome}, missa em {igreja_obj.nome}, horários de missa em Teresina, igreja católica em Teresina",
        canonical_url=request.path,
        image=igreja_obj.imagem if igreja_obj.imagem else None,
        og_type="website",
    )

    tipos_celebracao = (
        igreja_obj.tipos_celebracao
        .filter(
            ativo=True,
            exibir_no_site=True,
        )
        .annotate(
            ordem_recorrencia=Case(
                When(recorrencia="semanal", then=Value(1)),
                When(recorrencia="mensal_dia_fixo", then=Value(2)),
                When(recorrencia="mensal_dia_semana", then=Value(3)),
                When(recorrencia="data_especifica", then=Value(4)),
                default=Value(5),
                output_field=IntegerField(),
            ),
            ordem_dia=Case(
                When(dia="segunda", then=Value(1)),
                When(dia="terca", then=Value(2)),
                When(dia="quarta", then=Value(3)),
                When(dia="quinta", then=Value(4)),
                When(dia="sexta", then=Value(5)),
                When(dia="sabado", then=Value(6)),
                When(dia="domingo", then=Value(7)),
                default=Value(8),
                output_field=IntegerField(),
            ),
        )
        .order_by(
            "categoria",
            "ordem_recorrencia",
            "ordem_dia",
            "dia_mes",
            "data_especifica",
            "horario_inicio",
            "nome",
        )
    )

    grupos_celebracao = []

    for categoria, celebracoes_categoria in groupby(
        tipos_celebracao,
        key=lambda celebracao: celebracao.get_categoria_display(),
    ):
        dias = []

        for _, celebracoes_grupo in groupby(
            celebracoes_categoria,
            key=lambda celebracao: (
                celebracao.recorrencia,
                celebracao.dia,
                celebracao.dia_mes,
                celebracao.data_especifica,
                celebracao.nome if celebracao.recorrencia != "semanal" else "",
            ),
        ):
            celebracoes_grupo = list(celebracoes_grupo)
            primeira_celebracao = celebracoes_grupo[0]

            horarios = []
            for celebracao in celebracoes_grupo:
                horario_formatado = formatar_horario(celebracao.horario_inicio)
                if horario_formatado not in horarios:
                    horarios.append(horario_formatado)

            dias.append({
                "dia": obter_descricao_recorrencia(primeira_celebracao),
                "dia_slug": primeira_celebracao.dia,
                "nome": primeira_celebracao.nome,
                "recorrencia": primeira_celebracao.recorrencia,
                "horarios": horarios,
                "exige_agendamento": any(
                    celebracao.exige_agendamento for celebracao in celebracoes_grupo
                ),
            })

        grupos_celebracao.append({
            "categoria": categoria,
            "dias": dias,
        })

    latitude = igreja_obj.latitude
    longitude = igreja_obj.longitude

    google_maps_embed_url = None
    google_maps_directions_url = None

    if latitude is not None and longitude is not None:
        lat = f"{latitude:.6f}"
        lon = f"{longitude:.6f}"
        google_maps_embed_url = f"https://maps.google.com/maps?q={lat},{lon}&z=17&output=embed"
        google_maps_directions_url = f"https://www.google.com/maps?q={lat},{lon}"

    context = {
        "igreja": igreja_obj,
        "clerigos": clerigos,
        "tipos_celebracao": tipos_celebracao,
        "grupos_celebracao": grupos_celebracao,
        "google_maps_embed_url": google_maps_embed_url,
        "google_maps_directions_url": google_maps_directions_url,
        "seo": seo,
    }

    return render(request, "public/igreja.html", context)


@require_GET
def mapa_igrejas(request):
    latitude_usuario = request.GET.get("lat")
    longitude_usuario = request.GET.get("lon")

    lat_usuario_float = converter_coordenada(latitude_usuario, -90, 90)
    lon_usuario_float = converter_coordenada(longitude_usuario, -180, 180)

    localizacao_disponivel = (
        lat_usuario_float is not None
        and lon_usuario_float is not None
    )

    seo = build_seo(
        request,
        title="Mapa de Igrejas - Missa em Teresina",
        description="Encontre horários de missas, igrejas, confissões e celebrações católicas em Teresina. Acesse o mapa interativo para localizar as paróquias e comunidades próximas a você.",
        keywords="missa em teresina, mapa de igrejas, horários de missa, igrejas em teresina, celebração católica, paróquias em teresina",
        canonical_url="/mapa/",
        og_type="website",
        image=static("img/logo/mapa1200x630.png"),
    )

    igrejas_queryset = (
        Igreja.objects
        .filter(
            aberta_ao_publico=True,
            latitude__isnull=False,
            longitude__isnull=False,
        )
        .only(
            "id",
            "nome",
            "endereco",
            "bairro",
            "cidade",
            "paroquia",
            "capela",
            "telefone",
            "latitude",
            "longitude",
            "maps",
            "slug",
        )
        .order_by("nome")
    )

    igrejas_mapa = []

    for igreja_obj in igrejas_queryset:
        distancia_km = None

        if localizacao_disponivel:
            distancia_km = calcular_distancia(
                lat_usuario_float,
                lon_usuario_float,
                igreja_obj.latitude,
                igreja_obj.longitude,
            )

        igrejas_mapa.append({
            "id": igreja_obj.id,
            "nome": igreja_obj.nome,
            "tipo": obter_tipo_igreja(igreja_obj),
            "endereco": igreja_obj.endereco,
            "bairro": igreja_obj.bairro or "",
            "cidade": igreja_obj.cidade,
            "telefone": igreja_obj.telefone or "",
            "latitude": igreja_obj.latitude,
            "longitude": igreja_obj.longitude,
            "distancia_km": round(distancia_km, 2) if distancia_km is not None else None,
            "url": igreja_obj.get_absolute_url(),
            "maps": obter_url_maps(igreja_obj),
        })

    if localizacao_disponivel:
        igrejas_mapa.sort(
            key=lambda item: item["distancia_km"]
            if item["distancia_km"] is not None
            else 999999
        )
    else:
        igrejas_mapa.sort(key=lambda item: item["nome"])

    context = {
        "igrejas_mapa": igrejas_mapa,
        "total_igrejas": len(igrejas_mapa),
        "localizacao_disponivel": localizacao_disponivel,
        "latitude_usuario": lat_usuario_float,
        "longitude_usuario": lon_usuario_float,
        "seo": seo,
    }

    return render(request, "public/mapa.html", context)