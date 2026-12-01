from django.contrib import admin
from ..models import Clerigo


@admin.register(Clerigo)
class ClerigoAdmin(admin.ModelAdmin):
    list_display = ("nome", "grau_ordem", "situacao", "oficio", "paroco")
    list_per_page = 10
    list_display_links = ("nome",)
    list_filter = (
        "grau_ordem",
        "situacao",
        "paroco",
        "religioso",
        "monsenhor",
        "vigario_arq",
    )
    search_fields = ("nome", "oficio", "ordem", "sigla_ordem", "email")
    ordering = ("nome",)