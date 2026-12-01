from django.contrib import admin, messages
from django.db import transaction
from ..models import TipoCelebracao
from .forms import TipoCelebracaoAddForm
from .utils import duplicar_tipo_celebracao


@admin.register(TipoCelebracao)
class TipoCelebracaoAdmin(admin.ModelAdmin):
    form = TipoCelebracaoAddForm

    list_display = ("nome", "igreja", "dia", "horario_inicio", "ativo")
    search_fields = ("nome",)
    actions = [duplicar_tipo_celebracao]
    list_per_page = 10
    list_filter = ("igreja", "dia", "categoria", "recorrencia", "ativo")
    autocomplete_fields = ["igreja"]

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.select_related("igreja")

    def get_form(self, request, obj=None, **kwargs):
        if obj is None:
            kwargs["form"] = TipoCelebracaoAddForm
        return super().get_form(request, obj, **kwargs)

    def save_model(self, request, obj, form, change):
        if change:
            super().save_model(request, obj, form, change)
            return

        recorrencia = form.cleaned_data.get("recorrencia")
        dias_marcados = form.cleaned_data.get("dias_da_semana") or []

        if recorrencia not in ["semanal", "mensal_dia_semana"]:
            super().save_model(request, obj, form, change)
            return

        with transaction.atomic():
            total_criados = 0

            for dia in dias_marcados:
                TipoCelebracao.objects.create(
                    igreja=obj.igreja,
                    nome=obj.nome,
                    categoria=obj.categoria,
                    recorrencia=obj.recorrencia,
                    horario_inicio=obj.horario_inicio,
                    horario_fim=obj.horario_fim,
                    descricao=obj.descricao,
                    dia=dia,
                    dia_mes=obj.dia_mes,
                    data_especifica=obj.data_especifica,
                    semana_do_mes=obj.semana_do_mes,
                    exige_agendamento=obj.exige_agendamento,
                    exibir_no_site=obj.exibir_no_site,
                    ativo=obj.ativo,
                )
                total_criados += 1

            messages.success(
                request,
                f"{total_criados} celebração(ões) criada(s) com sucesso.",
            )