from datetime import time

from django.core.paginator import Paginator
from django.db.models import Case, IntegerField, Prefetch, Q, Value, When
from django.shortcuts import render
from django.utils import timezone

from ..models import Igreja, TipoCelebracao
from ..seo import build_seo
from ..utils import (
    DIAS_MAP,
    adicionar_dados_da_ocorrencia,
    calcular_distancia,
    calcular_proxima_ocorrencia,
    calcular_proxima_ocorrencia_completa,
    calcular_semana_do_mes,
    combinar_data_horario,
    converter_coordenada,
    converter_para_float,
    eh_ultima_ocorrencia_do_dia_no_mes,
    formatar_horario,
    obter_descricao_recorrencia,
    obter_filtro_para_data,
    obter_label_data,
    obter_proxima_data_por_dia,
)


def confissoes(request):
    busca = request.GET.get("q", "").strip()

    latitude_usuario = converter_para_float(request.GET.get("lat"))
    longitude_usuario = converter_para_float(request.GET.get("lon"))

    localizacao_disponivel = (
        latitude_usuario is not None
        and longitude_usuario is not None
    )

    seo = build_seo(
        request,
        title="Confissões em Teresina - Missa em Teresina",
        description="Encontre dias, horários e localizações de confissões nas igrejas, comunidades e Paróquias de Teresina.",
        keywords="confissão em teresina, horários de confissão, confissões em teresina, igrejas em teresina, celebração católica, paróquias em teresina",
        canonical_url="/confissoes/",
        og_type="website",
    )

    confissoes_queryset = (
        TipoCelebracao.objects
        .filter(
            categoria="confissao",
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
            "ordem_recorrencia",
            "ordem_dia",
            "semana_do_mes",
            "dia_mes",
            "data_especifica",
            "horario_inicio",
            "nome",
        )
    )

    igrejas_qs = (
        Igreja.objects
        .filter(
            aberta_ao_publico=True,
            tipos_celebracao__categoria="confissao",
            tipos_celebracao__ativo=True,
            tipos_celebracao__exibir_no_site=True,
        )
        .prefetch_related(
            Prefetch(
                "tipos_celebracao",
                queryset=confissoes_queryset,
                to_attr="confissoes",
            )
        )
        .distinct()
    )

    if busca:
        igrejas_qs = igrejas_qs.filter(
            Q(nome__icontains=busca)
            | Q(bairro__icontains=busca)
            | Q(cidade__icontains=busca)
            | Q(endereco__icontains=busca)
        )

    igrejas_lista = list(igrejas_qs)

    for igreja_obj in igrejas_lista:
        igreja_obj.distancia_km = None

        if localizacao_disponivel:
            igreja_obj.distancia_km = calcular_distancia(
                latitude_usuario,
                longitude_usuario,
                igreja_obj.latitude,
                igreja_obj.longitude,
            )

        for confissao in igreja_obj.confissoes:
            confissao.horario_formatado = formatar_horario(confissao.horario_inicio)
            confissao.descricao_recorrencia_calculada = obter_descricao_recorrencia(
                confissao
            )

    if localizacao_disponivel:
        igrejas_lista.sort(
            key=lambda igreja_obj: (
                igreja_obj.distancia_km is None,
                igreja_obj.distancia_km if igreja_obj.distancia_km is not None else 999999,
                igreja_obj.nome.lower(),
            )
        )
    else:
        igrejas_lista.sort(key=lambda igreja_obj: igreja_obj.nome.lower())

    paginator = Paginator(igrejas_lista, 12)
    page_obj = paginator.get_page(request.GET.get("page"))

    query_params = request.GET.copy()
    query_params.pop("page", None)

    context = {
        "page_obj": page_obj,
        "busca": busca,
        "latitude_usuario": latitude_usuario,
        "longitude_usuario": longitude_usuario,
        "localizacao_disponivel": localizacao_disponivel,
        "query_params": query_params.urlencode(),
        "seo": seo,
    }

    return render(request, "public/confissoes.html", context)


def missas(request):
    lat_user = request.GET.get("lat")
    lon_user = request.GET.get("lon")
    filtro_bairro = request.GET.get("bairro")
    filtro_dia = request.GET.get("dia")

    seo = build_seo(
        request,
        title="Missa em Teresina - Encontre sua celebração",
        description="Encontre horários de missas, igrejas, confissões e celebrações católicas em Teresina.",
        keywords="missa em teresina, horários de missa, igrejas em teresina, celebração católica, paróquias em teresina",
        canonical_url="/missas/",
        og_type="website",
    )

    try:
        lat_user = float(lat_user) if lat_user else None
        lon_user = float(lon_user) if lon_user else None
    except (TypeError, ValueError):
        lat_user = None
        lon_user = None

    localizacao_disponivel = lat_user is not None and lon_user is not None

    celebracoes_qs = (
        TipoCelebracao.objects
        .filter(
            ativo=True,
            exibir_no_site=True,
            igreja__aberta_ao_publico=True,
        )
        .select_related("igreja")
    )

    if filtro_bairro:
        celebracoes_qs = celebracoes_qs.filter(igreja__bairro=filtro_bairro)

    if filtro_dia:
        celebracoes_qs = celebracoes_qs.filter(
            Q(recorrencia="semanal", dia=filtro_dia)
            | Q(recorrencia="mensal_dia_semana", dia=filtro_dia)
        )

    agora = timezone.localtime(timezone.now())
    lista_final = []

    for celebracao in celebracoes_qs:
        proximo_dt = calcular_proxima_ocorrencia(celebracao)

        if not proximo_dt:
            continue

        distancia_km = calcular_distancia(
            lat_user,
            lon_user,
            celebracao.igreja.latitude,
            celebracao.igreja.longitude,
        )

        celebracao.proximo_dt = proximo_dt
        celebracao.segundos_restantes = (proximo_dt - agora).total_seconds()
        celebracao.distancia_km = distancia_km
        celebracao.label_data = obter_label_data(proximo_dt, agora)
        celebracao.horario_formatado = formatar_horario(celebracao.horario_inicio)
        celebracao.descricao_recorrencia_calculada = obter_descricao_recorrencia(
            celebracao,
            proximo_dt,
        )

        lista_final.append(celebracao)

    if localizacao_disponivel:
        lista_final.sort(
            key=lambda celebracao: (
                celebracao.segundos_restantes,
                celebracao.distancia_km if celebracao.distancia_km is not None else 999999,
                celebracao.igreja.nome.lower(),
                celebracao.nome.lower(),
            )
        )
    else:
        lista_final.sort(
            key=lambda celebracao: (
                celebracao.igreja.nome.lower(),
                celebracao.nome.lower(),
                celebracao.segundos_restantes,
            )
        )

    paginator = Paginator(lista_final, 15)
    page_obj = paginator.get_page(request.GET.get("page"))

    bairros = (
        Igreja.objects
        .exclude(bairro__isnull=True)
        .exclude(bairro__exact="")
        .values_list("bairro", flat=True)
        .distinct()
        .order_by("bairro")
    )

    dias_semana = [
        ("domingo", "Domingo"),
        ("segunda", "Segunda-feira"),
        ("terca", "Terça-feira"),
        ("quarta", "Quarta-feira"),
        ("quinta", "Quinta-feira"),
        ("sexta", "Sexta-feira"),
        ("sabado", "Sábado"),
    ]

    query_params = request.GET.copy()
    query_params.pop("page", None)

    context = {
        "seo": seo,
        "page_obj": page_obj,
        "bairros": bairros,
        "dias_semana": dias_semana,
        "filtro_bairro": filtro_bairro,
        "filtro_dia": filtro_dia,
        "lat_user": lat_user,
        "lon_user": lon_user,
        "localizacao_disponivel": localizacao_disponivel,
        "query_params": query_params.urlencode(),
    }

    return render(request, "public/proximas_celebracoes.html", context)


def missas_hoje(request):
    hoje = timezone.localdate()

    mapa_dias = {
        0: "segunda",
        1: "terca",
        2: "quarta",
        3: "quinta",
        4: "sexta",
        5: "sabado",
        6: "domingo",
    }

    dia_semana = mapa_dias[hoje.weekday()]
    dia_mes = hoje.day
    semana_do_mes = calcular_semana_do_mes(hoje)
    ultima_ocorrencia = eh_ultima_ocorrencia_do_dia_no_mes(hoje)

    filtro_mensal_dia_semana = Q(
        recorrencia="mensal_dia_semana",
        dia=dia_semana,
        semana_do_mes=semana_do_mes,
    )

    if ultima_ocorrencia:
        filtro_mensal_dia_semana |= Q(
            recorrencia="mensal_dia_semana",
            dia=dia_semana,
            semana_do_mes=-1,
        )

    missas_qs = (
        TipoCelebracao.objects
        .filter(
            Q(recorrencia="semanal", dia=dia_semana)
            | Q(recorrencia="mensal_dia_fixo", dia_mes=dia_mes)
            | filtro_mensal_dia_semana
            | Q(recorrencia="data_especifica", data_especifica=hoje),
            categoria__in=["missa", "missa_votiva"],
            ativo=True,
            exibir_no_site=True,
            igreja__aberta_ao_publico=True,
            horario_inicio__isnull=False,
        )
        .select_related("igreja")
        .order_by("horario_inicio", "igreja__nome")
    )

    contexto = {
        "hoje": hoje,
        "dia_semana": dia_semana,
        "missas": missas_qs,
        "total_missas": missas_qs.count(),
        "title": "Missas hoje em Teresina: horários, igrejas e bairros",
        "meta_description": (
            "Veja os horários de missas hoje em Teresina. "
            "Consulte igrejas, bairros, endereços e celebrações disponíveis."
        ),
    }

    return render(request, "public/missas_hoje.html", contexto)


def lista_celebracoes(request):
    agora = timezone.localtime(timezone.now())
    hoje = agora.date()

    seo = build_seo(
        request,
        title="Celebrações - Missa em Teresina",
        description="Confira as próximas celebrações nas igrejas de Teresina; tem filtragem por dia, bairro, horário e categoria.",
        keywords="arquidiocese de teresina, missas em teresina, confissões em teresina, novenas em teresina, adoração em teresina",
        canonical_url="/celebracoes/",
        og_type="website",
    )

    latitude = converter_coordenada(request.GET.get("lat"), -90, 90)
    longitude = converter_coordenada(request.GET.get("lng"), -180, 180)

    if latitude is not None and longitude is not None:
        request.session["localizacao_celebracoes"] = {
            "latitude": latitude,
            "longitude": longitude,
        }
    else:
        localizacao_salva = request.session.get("localizacao_celebracoes", {})
        latitude = converter_coordenada(localizacao_salva.get("latitude"), -90, 90)
        longitude = converter_coordenada(localizacao_salva.get("longitude"), -180, 180)

    possui_localizacao = latitude is not None and longitude is not None

    dia_selecionado = request.GET.get("dia", "").strip().lower()
    categoria_selecionada = request.GET.get("categoria", "").strip()
    bairro_selecionado = request.GET.get("bairro", "").strip()
    horario_selecionado = request.GET.get("horario_inicio", "").strip()

    possui_filtro_dia = dia_selecionado in DIAS_MAP
    categorias_validas = {valor for valor, _ in TipoCelebracao.CATEGORIAS}

    if categoria_selecionada not in categorias_validas:
        categoria_selecionada = ""

    celebracoes_queryset = (
        TipoCelebracao.objects
        .select_related("igreja")
        .filter(
            ativo=True,
            exibir_no_site=True,
            igreja__aberta_ao_publico=True,
        )
    )

    if categoria_selecionada:
        celebracoes_queryset = celebracoes_queryset.filter(
            categoria=categoria_selecionada
        )

    if bairro_selecionado:
        celebracoes_queryset = celebracoes_queryset.filter(
            igreja__bairro__iexact=bairro_selecionado
        )

    if horario_selecionado:
        try:
            horario_convertido = time.fromisoformat(horario_selecionado)
            celebracoes_queryset = celebracoes_queryset.filter(
                horario_inicio__gte=horario_convertido
            )
        except ValueError:
            horario_selecionado = ""

    celebracoes = []

    if possui_filtro_dia:
        data_referencia = obter_proxima_data_por_dia(hoje, dia_selecionado)
    elif not possui_localizacao:
        data_referencia = hoje
    else:
        data_referencia = None

    if data_referencia:
        celebracoes_queryset = celebracoes_queryset.filter(
            obter_filtro_para_data(data_referencia)
        )

        for celebracao in celebracoes_queryset:
            proximo_dt = combinar_data_horario(
                data_referencia,
                celebracao.horario_inicio,
            )
            adicionar_dados_da_ocorrencia(celebracao, proximo_dt, agora)

            if possui_localizacao:
                celebracao.distancia_km = calcular_distancia(
                    latitude,
                    longitude,
                    celebracao.igreja.latitude,
                    celebracao.igreja.longitude,
                )
                if celebracao.distancia_km is not None:
                    celebracao.distancia_km = round(celebracao.distancia_km, 1)
            else:
                celebracao.distancia_km = None

            celebracoes.append(celebracao)

        if possui_localizacao:
            celebracoes.sort(
                key=lambda celebracao: (
                    celebracao.distancia_km is None,
                    (
                        celebracao.distancia_km
                        if celebracao.distancia_km is not None
                        else float("inf")
                    ),
                    celebracao.horario_inicio or time.max,
                    celebracao.igreja.nome.lower(),
                )
            )
        else:
            celebracoes.sort(
                key=lambda celebracao: (
                    celebracao.horario_inicio or time.max,
                    celebracao.igreja.nome.lower(),
                    celebracao.nome.lower(),
                )
            )
    else:
        for celebracao in celebracoes_queryset:
            proximo_dt = calcular_proxima_ocorrencia_completa(celebracao, agora)

            if not proximo_dt:
                continue

            adicionar_dados_da_ocorrencia(celebracao, proximo_dt, agora)

            celebracao.distancia_km = calcular_distancia(
                latitude,
                longitude,
                celebracao.igreja.latitude,
                celebracao.igreja.longitude,
            )
            if celebracao.distancia_km is not None:
                celebracao.distancia_km = round(celebracao.distancia_km, 1)

            celebracoes.append(celebracao)

        celebracoes.sort(
            key=lambda celebracao: (
                celebracao.proximo_dt,
                celebracao.distancia_km is None,
                (
                    celebracao.distancia_km
                    if celebracao.distancia_km is not None
                    else float("inf")
                ),
                celebracao.igreja.nome.lower(),
            )
        )

    paginator = Paginator(celebracoes, 12)
    page_obj = paginator.get_page(request.GET.get("page"))

    parametros_paginacao = request.GET.copy()
    parametros_paginacao.pop("page", None)

    bairros = (
        Igreja.objects
        .filter(
            aberta_ao_publico=True,
            tipos_celebracao__ativo=True,
            tipos_celebracao__exibir_no_site=True,
        )
        .exclude(bairro__isnull=True)
        .exclude(bairro="")
        .values_list("bairro", flat=True)
        .order_by("bairro")
        .distinct()
    )

    contexto = {
        "seo": seo,
        "page_obj": page_obj,
        "celebracoes": page_obj.object_list,
        "dias": TipoCelebracao.DIAS,
        "categorias": TipoCelebracao.CATEGORIAS,
        "bairros": bairros,
        "dia_selecionado": dia_selecionado,
        "categoria_selecionada": categoria_selecionada,
        "bairro_selecionado": bairro_selecionado,
        "horario_selecionado": horario_selecionado,
        "possui_localizacao": possui_localizacao,
        "latitude": latitude,
        "longitude": longitude,
        "data_referencia": data_referencia,
        "hoje": hoje,
        "parametros_paginacao": parametros_paginacao.urlencode(),
    }

    return render(request, "public/lista_celebracoes.html", contexto)