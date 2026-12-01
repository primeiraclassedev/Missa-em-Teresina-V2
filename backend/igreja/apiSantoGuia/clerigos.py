from rest_framework.generics import RetrieveAPIView
from rest_framework.permissions import AllowAny

from ..models import Clerigo
from ..serializador import ClerigoSerializer


class ClerigoDetailView(RetrieveAPIView):
    """Exibe os detalhes de um clérigo pelo slug."""

    serializer_class = ClerigoSerializer
    permission_classes = [AllowAny]
    lookup_field = "slug"

    queryset = Clerigo.objects.all()