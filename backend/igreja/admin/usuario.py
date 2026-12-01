from django.contrib import admin
from ..models import Usuario


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ("email", "nome", "username")
    search_fields = ("email", "nome", "username")