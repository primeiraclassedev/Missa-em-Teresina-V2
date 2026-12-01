from django.db.models import Case, IntegerField, When
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from ..models import Igreja
from ..serielizer import (
    IgrejaProximaSerializer,
    IgrejaSerializer,
    TipoCelebracaoSerializer,
)
from ..utils import calcular_distancia


@api_view(["GET"])
def igrejas_proximas(request):
    latitude = request.query_params.get("latitude")
    longitude = request.query_params.get("longitude")

    if latitude is None or longitude is None:
        return Response(
            {
                "erro": "Informe latitude e longitude. Exemplo: ?latitude=-5.0892&longitude=-42.8016"
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        latitude_usuario = float(latitude)
        longitude_usuario = float(longitude)
    except ValueError:
        return Response(
            {"erro": "Latitude e longitude devem ser valores numéricos."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if not -90 <= latitude_usuario <= 90:
        return Response(
            {"erro": "Latitude inválida. O valor deve estar entre -90 e 90."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if not -180 <= longitude_usuario <= 180:
        return Response(
            {"erro": "Longitude inválida. O valor deve estar entre -180 e 180."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    igrejas_qs = Igreja.objects.filter(
        latitude__isnull=False,
        longitude__isnull=False,
        aberta_ao_publico=True,
    )

    igrejas_com_distancia = []

    for igreja_obj in igrejas_qs:
        distancia = calcular_distancia(
            latitude_usuario,
            longitude_usuario,
            igreja_obj.latitude,
            igreja_obj.longitude,
        )
        igreja_obj.distancia_km = round(distancia, 2)
        igrejas_com_distancia.append(igreja_obj)

    igrejas_mais_proximas = sorted(
        igrejas_com_distancia,
        key=lambda item: item.distancia_km,
    )[:5]

    serializer = IgrejaProximaSerializer(
        igrejas_mais_proximas,
        many=True,
        context={"request": request},
    )

    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(["GET"])
def igreja_celebracoes_detail(request, slug):
    igreja_obj = get_object_or_404(Igreja, slug=slug)

    ordem_dias = Case(
        When(dia="segunda", then=1),
        When(dia="terca", then=2),
        When(dia="quarta", then=3),
        When(dia="quinta", then=4),
        When(dia="sexta", then=5),
        When(dia="sabado", then=6),
        When(dia="domingo", then=7),
        default=8,
        output_field=IntegerField(),
    )

    celebracoes = (
        igreja_obj.tipos_celebracao
        .filter(
            ativo=True,
            exibir_no_site=True,
        )
        .annotate(ordem_dia=ordem_dias)
        .order_by(
            "ordem_dia",
            "horario_inicio",
            "categoria",
            "nome",
        )
    )

    serializer = TipoCelebracaoSerializer(
        celebracoes,
        many=True,
        context={"request": request},
    )

    return Response(
        {
            "igreja": {
                "id": igreja_obj.id,
                "nome": igreja_obj.nome,
                "slug": igreja_obj.slug,
                "bairro": igreja_obj.bairro,
                "cidade": igreja_obj.cidade,
            },
            "total": celebracoes.count(),
            "celebracoes": serializer.data,
        },
        status=status.HTTP_200_OK,
    )


class IgrejaListView(ListAPIView):
    queryset = Igreja.objects.filter(aberta_ao_publico=True).order_by("nome")
    serializer_class = IgrejaSerializer
    permission_classes = [AllowAny]