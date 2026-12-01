from datetime import date

from django.http import Http404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from ..models import Clerigo, Contato, Igreja, TipoCelebracao
from ..serializador import (
    ContatoSerializer,
    QuantidadesClassesSerializer,
    SantoDoDiaSerializer,
)
from ..utils import buscar_santo_do_dia, obter_ip_cliente


class ContatoCreateAPIView(generics.CreateAPIView):
    queryset = Contato.objects.all()
    serializer_class = ContatoSerializer
    authentication_classes = []
    permission_classes = []

    def perform_create(self, serializer):
        serializer.save(ip_contato=obter_ip_cliente(self.request))

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)

        return Response(
            {
                "sucesso": True,
                "mensagem": "Contato enviado com sucesso.",
                "contato": serializer.data,
            },
            status=status.HTTP_201_CREATED,
        )


class SantoDoDiaAPIView(APIView):
    def get(self, request, data=None):
        if data is None:
            data = date.today().strftime("%Y-%m-%d")

        try:
            santo = buscar_santo_do_dia(data)
        except Http404 as e:
            return Response(
                {"detail": str(e)},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = SantoDoDiaSerializer(santo)
        return Response(serializer.data)


class QuantidadesClassesView(APIView):
    def get(self, request):
        dados = {
            "igrejas": Igreja.objects.count(),
            "celebracoes": TipoCelebracao.objects.count(),
            "sacerdotes": Clerigo.objects.count(),
        }

        serializer = QuantidadesClassesSerializer(dados)
        return Response(serializer.data, status=status.HTTP_200_OK)