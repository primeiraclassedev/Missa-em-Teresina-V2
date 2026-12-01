from django.shortcuts import get_object_or_404
from rest_framework import filters, status
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from ..models import Igreja, TipoCelebracao
from ..serializador import (
    IgrejaProximaSerializer,
    IgrejaResumoSerializer,
    IgrejaSerializer,
    LocalizacaoMapaSerializer,
    MapaIgrejasSerializer,
    TipoCelebracaoSerializer,
)
from .utils import calcular_distancia, ordem_dias_semana


class IgrejaListView(ListAPIView):
    """
    Lista as igrejas abertas ao público com suporte a busca, filtros e ordenação por proximidade.
    """

    serializer_class = IgrejaResumoSerializer
    permission_classes = [AllowAny]

    filter_backends = [
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    search_fields = ["nome", "bairro"]
    ordering_fields = ["nome", "bairro", "cidade"]
    ordering = ["nome"]

    def get_queryset(self):
        queryset = Igreja.objects.filter(aberta_ao_publico=True)

        cidade = self.request.query_params.get("cidade")
        bairro = self.request.query_params.get("bairro")
        tipo = self.request.query_params.get("tipo")

        if cidade:
            queryset = queryset.filter(cidade__icontains=cidade)

        if bairro:
            queryset = queryset.filter(bairro__icontains=bairro)

        if tipo == "paroquia":
            queryset = queryset.filter(paroquia=True)
        elif tipo == "capela":
            queryset = queryset.filter(capela=True)

        return queryset

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())

        latitude = request.query_params.get("latitude")
        longitude = request.query_params.get("longitude")

        if latitude is not None or longitude is not None:
            if latitude is None or longitude is None:
                return Response(
                    {
                        "erro": (
                            "Informe latitude e longitude juntas. "
                            "Exemplo: ?latitude=-5.0892&longitude=-42.8016"
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            try:
                latitude_usuario = float(latitude)
                longitude_usuario = float(longitude)
            except (TypeError, ValueError):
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

            igrejas = []

            for igreja in queryset:
                igreja.distancia_km = calcular_distancia(
                    latitude_usuario,
                    longitude_usuario,
                    igreja.latitude,
                    igreja.longitude,
                )
                igrejas.append(igreja)

            igrejas.sort(
                key=lambda igreja: (
                    igreja.distancia_km is None,
                    (
                        igreja.distancia_km
                        if igreja.distancia_km is not None
                        else float("inf")
                    ),
                    igreja.nome.lower(),
                )
            )

            queryset = igrejas

        page = self.paginate_queryset(queryset)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class IgrejaDetailView(RetrieveAPIView):
    """Exibe os dados completos de uma igreja pelo slug."""

    serializer_class = IgrejaSerializer
    permission_classes = [AllowAny]
    lookup_field = "slug"

    queryset = (
        Igreja.objects
        .filter(aberta_ao_publico=True)
        .prefetch_related("clerigos")
    )


class IgrejasProximasView(APIView):
    """Retorna as cinco igrejas mais próximas."""

    permission_classes = [AllowAny]

    def get(self, request):
        latitude = request.query_params.get("latitude")
        longitude = request.query_params.get("longitude")

        if latitude is None or longitude is None:
            return Response(
                {
                    "erro": (
                        "Informe latitude e longitude. "
                        "Exemplo: ?latitude=-5.0892&longitude=-42.8016"
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            latitude_usuario = float(latitude)
            longitude_usuario = float(longitude)
        except (TypeError, ValueError):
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

        igrejas = Igreja.objects.filter(
            latitude__isnull=False,
            longitude__isnull=False,
            aberta_ao_publico=True,
        )

        igrejas_com_distancia = []

        for igreja in igrejas:
            distancia = calcular_distancia(
                latitude_usuario,
                longitude_usuario,
                igreja.latitude,
                igreja.longitude,
            )

            if distancia is None:
                continue

            igreja.distancia_km = distancia
            igrejas_com_distancia.append(igreja)

        igrejas_com_distancia.sort(key=lambda item: item.distancia_km)
        cinco_mais_proximas = igrejas_com_distancia[:5]

        serializer = IgrejaProximaSerializer(
            cinco_mais_proximas,
            many=True,
            context={"request": request},
        )

        return Response(
            {
                "total": len(serializer.data),
                "resultados": serializer.data,
            },
            status=status.HTTP_200_OK,
        )


class IgrejaCelebracoesListView(ListAPIView):
    """Lista as celebrações de uma igreja específica."""

    serializer_class = TipoCelebracaoSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        igreja = get_object_or_404(
            Igreja,
            slug=self.kwargs["slug"],
            aberta_ao_publico=True,
        )

        return (
            TipoCelebracao.objects
            .filter(
                igreja=igreja,
                ativo=True,
                exibir_no_site=True,
            )
            .select_related("igreja")
            .annotate(ordem_dia=ordem_dias_semana())
            .order_by(
                "ordem_dia",
                "horario_inicio",
                "categoria",
                "nome",
            )
        )


class MapaIgrejasAPIView(APIView):
    """Retorna as igrejas com coordenadas para exibição no mapa."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        parametros_serializer = LocalizacaoMapaSerializer(data=request.query_params)
        parametros_serializer.is_valid(raise_exception=True)

        latitude_usuario = parametros_serializer.validated_data.get("lat")
        longitude_usuario = parametros_serializer.validated_data.get("lon")

        localizacao_disponivel = (
            latitude_usuario is not None
            and longitude_usuario is not None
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

        serializer = MapaIgrejasSerializer(
            igrejas_queryset,
            many=True,
            context={
                "request": request,
                "latitude_usuario": latitude_usuario,
                "longitude_usuario": longitude_usuario,
            },
        )

        igrejas = list(serializer.data)

        if localizacao_disponivel:
            igrejas.sort(
                key=lambda igreja: (
                    igreja["distancia_km"]
                    if igreja["distancia_km"] is not None
                    else float("inf")
                )
            )
        else:
            igrejas.sort(key=lambda igreja: igreja["nome"].lower())

        return Response(
            {
                "sucesso": True,
                "total_igrejas": len(igrejas),
                "localizacao_disponivel": localizacao_disponivel,
                "localizacao_usuario": {
                    "latitude": latitude_usuario,
                    "longitude": longitude_usuario,
                },
                "igrejas": igrejas,
            },
            status=status.HTTP_200_OK,
        )