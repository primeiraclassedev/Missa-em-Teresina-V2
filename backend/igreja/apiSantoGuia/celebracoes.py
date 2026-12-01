import unicodedata
from datetime import datetime, time

from django.db.models import Q
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from ..models import TipoCelebracao
from ..serializador import LocalizacaoMapaSerializer, TipoCelebracaoSerializer
from .pagination import CelebracoesPagination
from .utils import (
    calcular_distancia,
    calcular_proxima_ocorrencia,
    obter_agora_local,
    obter_limite,
)


class ProximasCelebracoesView(APIView):
    """Retorna a próxima ocorrência de cada celebração cadastrada."""

    permission_classes = [AllowAny]
    categoria_fixa = None

    def get_queryset(self, request):
        queryset = (
            TipoCelebracao.objects
            .filter(
                ativo=True,
                exibir_no_site=True,
                igreja__aberta_ao_publico=True,
            )
            .select_related("igreja")
        )

        categoria = self.categoria_fixa or request.query_params.get("categoria")
        igreja_slug = request.query_params.get("igreja")
        cidade = request.query_params.get("cidade")
        bairro = request.query_params.get("bairro")
        search = request.query_params.get("search")

        if categoria:
            queryset = queryset.filter(categoria=categoria)

        if igreja_slug:
            queryset = queryset.filter(igreja__slug=igreja_slug)

        if cidade:
            queryset = queryset.filter(igreja__cidade__icontains=cidade)

        if bairro:
            queryset = queryset.filter(igreja__bairro__icontains=bairro)

        if search:
            queryset = queryset.filter(
                Q(nome__icontains=search)
                | Q(igreja__nome__icontains=search)
                | Q(igreja__bairro__icontains=search)
                | Q(igreja__cidade__icontains=search)
            )

        return queryset

    def get(self, request):
        limite = obter_limite(request)
        agora = obter_agora_local()

        resultados = []

        for celebracao in self.get_queryset(request):
            proxima_data = calcular_proxima_ocorrencia(celebracao, agora=agora)

            if proxima_data is None:
                continue

            celebracao.proxima_data = proxima_data
            resultados.append(celebracao)

        resultados.sort(
            key=lambda item: (
                item.proxima_data,
                item.horario_inicio or time.min,
                item.igreja.nome.lower(),
                item.nome.lower(),
            )
        )

        total_encontrado = len(resultados)
        resultados = resultados[:limite]

        serializer = TipoCelebracaoSerializer(
            resultados,
            many=True,
            context={"request": request},
        )

        return Response(
            {
                "total_encontrado": total_encontrado,
                "quantidade_retornada": len(resultados),
                "limite": limite,
                "resultados": serializer.data,
            },
            status=status.HTTP_200_OK,
        )


class AdoracaoListView(ProximasCelebracoesView):
    """Lista as próximas adorações."""

    categoria_fixa = "adoracao"


class ConfissaoListView(ProximasCelebracoesView):
    """Lista as próximas confissões."""

    categoria_fixa = "confissao"


class CelebracoesProximasPorLocalizacaoView(APIView):
    """Classe-base para buscar celebrações nas igrejas mais próximas."""

    permission_classes = [AllowAny]

    categorias = ()
    limite = 3
    tipo_resultado = "celebracoes"

    def obter_localizacao(self, request):
        latitude = request.query_params.get("lat") or request.query_params.get("latitude")
        longitude = request.query_params.get("lon") or request.query_params.get("longitude")

        dados = {}
        if latitude is not None:
            dados["lat"] = latitude
        if longitude is not None:
            dados["lon"] = longitude

        localizacao_serializer = LocalizacaoMapaSerializer(data=dados)
        localizacao_serializer.is_valid(raise_exception=True)

        latitude_usuario = localizacao_serializer.validated_data.get("lat")
        longitude_usuario = localizacao_serializer.validated_data.get("lon")

        if latitude_usuario is None or longitude_usuario is None:
            raise ValidationError(
                {
                    "localizacao": (
                        "Informe latitude e longitude. "
                        "Exemplo: ?lat=-5.0892&lon=-42.8016"
                    )
                }
            )

        return latitude_usuario, longitude_usuario

    def get_queryset(self):
        return (
            TipoCelebracao.objects
            .filter(
                categoria__in=self.categorias,
                ativo=True,
                exibir_no_site=True,
                igreja__aberta_ao_publico=True,
                igreja__latitude__isnull=False,
                igreja__longitude__isnull=False,
            )
            .select_related("igreja")
        )

    def get(self, request):
        latitude_usuario, longitude_usuario = self.obter_localizacao(request)
        agora = obter_agora_local()

        resultados_por_igreja = {}
        distancias_igrejas = {}

        for celebracao in self.get_queryset():
            igreja = celebracao.igreja

            if igreja.pk not in distancias_igrejas:
                distancias_igrejas[igreja.pk] = calcular_distancia(
                    latitude_usuario,
                    longitude_usuario,
                    igreja.latitude,
                    igreja.longitude,
                )

            distancia = distancias_igrejas[igreja.pk]
            if distancia is None:
                continue

            proxima_data = calcular_proxima_ocorrencia(celebracao, agora=agora)
            if proxima_data is None:
                continue

            celebracao.proxima_data = proxima_data
            celebracao.igreja.distancia_km = distancia

            celebracao_atual = resultados_por_igreja.get(igreja.pk)

            if celebracao_atual is None:
                resultados_por_igreja[igreja.pk] = celebracao
                continue

            chave_nova = (
                celebracao.proxima_data,
                celebracao.horario_inicio or time.min,
                celebracao.nome.lower(),
            )
            chave_atual = (
                celebracao_atual.proxima_data,
                celebracao_atual.horario_inicio or time.min,
                celebracao_atual.nome.lower(),
            )

            if chave_nova < chave_atual:
                resultados_por_igreja[igreja.pk] = celebracao

        resultados = list(resultados_por_igreja.values())
        resultados.sort(
            key=lambda celebracao: (
                celebracao.igreja.distancia_km,
                celebracao.proxima_data,
                celebracao.horario_inicio or time.min,
                celebracao.igreja.nome.lower(),
            )
        )

        total_encontrado = len(resultados)
        resultados = resultados[:self.limite]

        serializer = TipoCelebracaoSerializer(
            resultados,
            many=True,
            context={"request": request},
        )

        return Response(
            {
                "sucesso": True,
                "tipo": self.tipo_resultado,
                "categorias": list(self.categorias),
                "total_encontrado": total_encontrado,
                "quantidade_retornada": len(resultados),
                "limite": self.limite,
                "localizacao_usuario": {
                    "latitude": latitude_usuario,
                    "longitude": longitude_usuario,
                },
                "resultados": serializer.data,
            },
            status=status.HTTP_200_OK,
        )


class MissasProximasView(CelebracoesProximasPorLocalizacaoView):
    """Retorna as missas ou missas votivas das igrejas mais próximas."""

    categorias = ("missa", "missa_votiva")
    tipo_resultado = "missas"


class ConfissoesProximasView(CelebracoesProximasPorLocalizacaoView):
    """Retorna as confissões das igrejas mais próximas."""

    categorias = ("confissao",)
    tipo_resultado = "confissoes"


class AdoracoesProximasView(CelebracoesProximasPorLocalizacaoView):
    """Retorna as adorações ao Santíssimo das igrejas mais próximas."""

    categorias = ("adoracao",)
    tipo_resultado = "adoracoes"


class ProximasCelebracoesPorCategoriaListView(APIView):
    """Classe-base para listar as próximas celebrações com filtros, ordenação e paginação."""

    permission_classes = [AllowAny]
    pagination_class = CelebracoesPagination

    categorias = ()
    tipo_resultado = "celebracoes"

    DIAS_SEMANA = {
        "segunda": 0,
        "segunda-feira": 0,
        "terca": 1,
        "terca-feira": 1,
        "quarta": 2,
        "quarta-feira": 2,
        "quinta": 3,
        "quinta-feira": 3,
        "sexta": 4,
        "sexta-feira": 4,
        "sabado": 5,
        "domingo": 6,
    }

    ORDENACOES_VALIDAS = {"inicio", "proximidade"}

    def get_queryset(self):
        return (
            TipoCelebracao.objects
            .filter(
                categoria__in=self.categorias,
                ativo=True,
                exibir_no_site=True,
                igreja__aberta_ao_publico=True,
                horario_inicio__isnull=False,
            )
            .select_related("igreja")
        )

    @staticmethod
    def normalizar_texto(valor):
        if not valor:
            return ""

        valor = str(valor).strip().lower()
        valor = "".join(
            caractere
            for caractere in unicodedata.normalize("NFD", valor)
            if unicodedata.category(caractere) != "Mn"
        )
        return valor.replace("_", "-").replace(" ", "-")

    def obter_filtro_dia(self, request):
        valor_original = request.query_params.get("dia")
        if not valor_original:
            return None, None

        valor_normalizado = self.normalizar_texto(valor_original)
        numero_dia = self.DIAS_SEMANA.get(valor_normalizado)

        if numero_dia is None:
            raise ValidationError(
                {
                    "dia": (
                        "Dia da semana inválido. Use: "
                        "segunda, terca, quarta, quinta, sexta, sabado ou domingo."
                    )
                }
            )

        return numero_dia, valor_normalizado

    @staticmethod
    def obter_filtro_horario(request, parametro):
        valor = request.query_params.get(parametro)
        if not valor:
            return None

        try:
            return datetime.strptime(valor, "%H:%M").time()
        except (TypeError, ValueError):
            raise ValidationError(
                {
                    parametro: (
                        "O horário deve estar no formato HH:MM. Exemplo: 07:30."
                    )
                }
            )

    def obter_ordenacao(self, request):
        ordenacao = request.query_params.get("ordenar", "inicio").strip().lower()

        if ordenacao not in self.ORDENACOES_VALIDAS:
            raise ValidationError(
                {
                    "ordenar": "Ordenação inválida. Use 'inicio' ou 'proximidade'."
                }
            )

        return ordenacao

    def obter_localizacao(self, request, obrigatoria=False):
        latitude = request.query_params.get("lat") or request.query_params.get("latitude")
        longitude = request.query_params.get("lon") or request.query_params.get("longitude")

        if latitude is None and longitude is None:
            if obrigatoria:
                raise ValidationError(
                    {
                        "localizacao": (
                            "Para ordenar por proximidade, informe latitude e longitude. "
                            "Exemplo: ?ordenar=proximidade&lat=-5.0892&lon=-42.8016"
                        )
                    }
                )
            return None, None

        dados = {}
        if latitude is not None:
            dados["lat"] = latitude
        if longitude is not None:
            dados["lon"] = longitude

        serializer = LocalizacaoMapaSerializer(data=dados)
        serializer.is_valid(raise_exception=True)

        latitude_usuario = serializer.validated_data.get("lat")
        longitude_usuario = serializer.validated_data.get("lon")

        if obrigatoria and (latitude_usuario is None or longitude_usuario is None):
            raise ValidationError(
                {
                    "localizacao": (
                        "Informe latitude e longitude para ordenar por proximidade."
                    )
                }
            )

        return latitude_usuario, longitude_usuario

    def get(self, request):
        agora = obter_agora_local()

        numero_dia, dia_informado = self.obter_filtro_dia(request)
        horario_de = self.obter_filtro_horario(request, "horario_de")
        horario_ate = self.obter_filtro_horario(request, "horario_ate")

        if (
            horario_de is not None
            and horario_ate is not None
            and horario_de > horario_ate
        ):
            raise ValidationError(
                {
                    "horarios": (
                        "O horário inicial não pode ser maior que o horário final."
                    )
                }
            )

        ordenacao = self.obter_ordenacao(request)
        latitude_usuario, longitude_usuario = self.obter_localizacao(
            request,
            obrigatoria=(ordenacao == "proximidade"),
        )

        queryset = self.get_queryset()

        if horario_de is not None:
            queryset = queryset.filter(horario_inicio__gte=horario_de)

        if horario_ate is not None:
            queryset = queryset.filter(horario_inicio__lte=horario_ate)

        resultados = []
        distancias_igrejas = {}

        for celebracao in queryset.iterator(chunk_size=200):
            proxima_data = calcular_proxima_ocorrencia(celebracao, agora=agora)

            if proxima_data is None:
                continue

            if numero_dia is not None and proxima_data.weekday() != numero_dia:
                continue

            celebracao.proxima_data = proxima_data
            igreja = celebracao.igreja

            if latitude_usuario is not None and longitude_usuario is not None:
                if igreja.pk not in distancias_igrejas:
                    distancias_igrejas[igreja.pk] = calcular_distancia(
                        latitude_usuario,
                        longitude_usuario,
                        igreja.latitude,
                        igreja.longitude,
                    )
                igreja.distancia_km = distancias_igrejas[igreja.pk]
            else:
                igreja.distancia_km = None

            resultados.append(celebracao)

        if ordenacao == "proximidade":
            resultados.sort(
                key=lambda celebracao: (
                    celebracao.igreja.distancia_km is None,
                    (
                        celebracao.igreja.distancia_km
                        if celebracao.igreja.distancia_km is not None
                        else float("inf")
                    ),
                    celebracao.proxima_data,
                    celebracao.horario_inicio or time.max,
                    celebracao.igreja.nome.lower(),
                    celebracao.nome.lower(),
                )
            )
        else:
            resultados.sort(
                key=lambda celebracao: (
                    celebracao.proxima_data,
                    celebracao.horario_inicio or time.max,
                    celebracao.igreja.nome.lower(),
                    celebracao.nome.lower(),
                )
            )

        total_encontrado = len(resultados)
        paginator = self.pagination_class()
        resultados_paginados = paginator.paginate_queryset(
            resultados,
            request,
            view=self,
        )

        serializer = TipoCelebracaoSerializer(
            resultados_paginados,
            many=True,
            context={"request": request},
        )
        pagina = paginator.page

        return Response(
            {
                "sucesso": True,
                "tipo": self.tipo_resultado,
                "categorias": list(self.categorias),
                "ordenacao": ordenacao,
                "total_encontrado": total_encontrado,
                "filtros": {
                    "dia": dia_informado,
                    "horario_de": (
                        horario_de.strftime("%H:%M") if horario_de else None
                    ),
                    "horario_ate": (
                        horario_ate.strftime("%H:%M") if horario_ate else None
                    ),
                },
                "localizacao_usuario": (
                    {
                        "latitude": latitude_usuario,
                        "longitude": longitude_usuario,
                    }
                    if (
                        latitude_usuario is not None
                        and longitude_usuario is not None
                    )
                    else None
                ),
                "paginacao": {
                    "pagina_atual": pagina.number,
                    "itens_por_pagina": paginator.page_size,
                    "total_paginas": pagina.paginator.num_pages,
                    "total_itens": pagina.paginator.count,
                    "tem_proxima": pagina.has_next(),
                    "tem_anterior": pagina.has_previous(),
                    "proxima": paginator.get_next_link(),
                    "anterior": paginator.get_previous_link(),
                },
                "resultados": serializer.data,
            },
            status=status.HTTP_200_OK,
        )


class ProximasMissasListView(ProximasCelebracoesPorCategoriaListView):
    """Lista missas normais e missas votivas."""

    categorias = ("missa", "missa_votiva")
    tipo_resultado = "proximas_missas"


class ProximasConfissoesListView(ProximasCelebracoesPorCategoriaListView):
    """Lista as próximas confissões."""

    categorias = ("confissao",)
    tipo_resultado = "proximas_confissoes"


class ProximasAdoracoesListView(ProximasCelebracoesPorCategoriaListView):
    """Lista as próximas adorações ao Santíssimo."""

    categorias = ("adoracao",)
    tipo_resultado = "proximas_adoracoes"


class ProximasCelebracoesPalavraListView(ProximasCelebracoesPorCategoriaListView):
    """Lista as próximas celebrações da Palavra."""

    categorias = ("celebracao",)
    tipo_resultado = "proximas_celebracoes_palavra"


class ProximasNovenasListView(ProximasCelebracoesPorCategoriaListView):
    """Lista as próximas novenas."""

    categorias = ("novena",)
    tipo_resultado = "proximas_novenas"