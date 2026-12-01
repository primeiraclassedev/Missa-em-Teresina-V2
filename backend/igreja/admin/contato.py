from django.contrib import admin
from ..models import Contato


@admin.register(Contato)
class ContatoAdmin(admin.ModelAdmin):
    list_display = ("nome", "data")
    search_fields = ("nome",)
    list_per_page = 10