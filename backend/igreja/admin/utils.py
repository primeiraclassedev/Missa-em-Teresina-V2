import copy
from django.contrib import admin


@admin.action(description="Duplicar Celebração")
def duplicar_tipo_celebracao(modeladmin, request, queryset):
    for obj in queryset:
        obj_copy = copy.copy(obj)
        obj_copy.pk = None
        obj_copy.save()

    modeladmin.message_user(request, "TipoCelebracao duplicado com sucesso.")