from django import forms
from ..models import TipoCelebracao


class TipoCelebracaoAddForm(forms.ModelForm):
    dias_da_semana = forms.MultipleChoiceField(
        label="Dias da Semana",
        choices=TipoCelebracao.DIAS,
        widget=forms.CheckboxSelectMultiple,
        required=False,
        help_text="Marque um ou mais dias. Será criada uma celebração para cada dia marcado.",
    )

    class Meta:
        model = TipoCelebracao
        fields = (
            "igreja",
            "nome",
            "categoria",
            "recorrencia",
            "dias_da_semana",
            "dia",
            "horario_inicio",
            "horario_fim",
            "descricao",
            "dia_mes",
            "data_especifica",
            "semana_do_mes",
            "exige_agendamento",
            "exibir_no_site",
            "ativo",
        )
        widgets = {
            "dia": forms.HiddenInput(),
        }

    def clean(self):
        cleaned_data = super().clean()

        recorrencia = cleaned_data.get("recorrencia")
        dias_da_semana = cleaned_data.get("dias_da_semana") or []
        semana_do_mes = cleaned_data.get("semana_do_mes")

        if recorrencia == "semanal":
            if not dias_da_semana:
                raise forms.ValidationError(
                    "Marque pelo menos um dia da semana."
                )
            cleaned_data["dia"] = dias_da_semana[0]

        elif recorrencia == "mensal_dia_semana":
            if not dias_da_semana:
                raise forms.ValidationError(
                    "Marque o dia da semana da celebração. Exemplo: sábado."
                )
            if not semana_do_mes:
                raise forms.ValidationError(
                    "Informe a semana do mês. Exemplo: Primeiro."
                )
            cleaned_data["dia"] = dias_da_semana[0]

        return cleaned_data