from django.contrib import admin
from django.db.models import Count
from ..models import Igreja
from .filters import ClerigosListFilter


@admin.register(Igreja)
class IgrejaAdmin(admin.ModelAdmin):
    list_display = (
        "nome",
        "cidade",
        "bairro",
        "paroquia",
        "capela",
        "tem_clerigos",
        "celebracoes",
        "foto",
    )
    search_fields = ("nome", "cidade", "bairro")
    list_filter = (
        "paroquia",
        "capela",
        "bairro",
        ClerigosListFilter,
    )
    list_per_page = 10

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.annotate(
            num_celebracoes=Count("tipos_celebracao", distinct=True),
            num_clerigos=Count("clerigos", distinct=True),
        )

    @admin.display(description="Celebrações", ordering="num_celebracoes")
    def celebracoes(self, obj):
        return obj.num_celebracoes

    @admin.display(boolean=True, description="Clérigos?", ordering="num_clerigos")
    def tem_clerigos(self, obj):
        return obj.num_clerigos > 0

    @admin.display(boolean=True, description="Foto?")
    def foto(self, obj):
        return bool(obj.imagem)