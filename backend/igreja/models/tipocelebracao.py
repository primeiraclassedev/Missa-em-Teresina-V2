from datetime import datetime, timedelta

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from ..models import Igreja

class TipoCelebracao(models.Model):
    CATEGORIAS = [
        ("missa", "Santa Missa"),
        ("missa_votiva", "Missa Votiva"),
        ("novena", "Novena"),
        ("missa_corpo_presente", "Missa de Corpo Presente"),
        ("celebracao", "Celebração da Palavra"),
        ("adoracao", "Adoração ao Santíssimo"),
        ("batismo", "Batismo"),
        ("casamento", "Casamento"),
        ("confissao", "Confissão"),
        ("outros", "Outros"),
    ]

    DIAS = [
        ("segunda", "Segunda-feira"),
        ("terca", "Terça-feira"),
        ("quarta", "Quarta-feira"),
        ("quinta", "Quinta-feira"),
        ("sexta", "Sexta-feira"),
        ("sabado", "Sábado"),
        ("domingo", "Domingo"),
    ]

    ORDEM_SEMANA = [
        (1, "1ª"),
        (2, "2ª"),
        (3, "3ª"),
        (4, "4ª"),
        (5, "5ª"),
        (-1, "Última"),
    ]

    RECORRENCIAS = [
        ("semanal", "Semanal"),
        ("mensal_dia_fixo", "Mensal em dia fixo"),
        ("mensal_dia_semana", "Mensal por dia da semana"),
        ("data_especifica", "Data específica"),
    ]

    igreja = models.ForeignKey(
        Igreja,
        on_delete=models.CASCADE,
        related_name="tipos_celebracao",
    )
    nome = models.CharField("Nome", max_length=100)
    categoria = models.CharField("Categoria", max_length=30, choices=CATEGORIAS)
    recorrencia = models.CharField(
        "Recorrência",
        max_length=30,
        choices=RECORRENCIAS,
        default="semanal",
    )
    horario_inicio = models.TimeField("Horário de Início", blank=True, null=True)
    horario_fim = models.TimeField("Horário de Término", blank=True, null=True)
    descricao = models.TextField("Descrição", blank=True, null=True)
    dia = models.CharField(
        "Dia da Semana",
        max_length=20,
        choices=DIAS,
        blank=True,
        null=True,
    )
    dia_mes = models.PositiveIntegerField(
        "Dia do Mês",
        blank=True,
        null=True,
        validators=[MinValueValidator(1), MaxValueValidator(31)],
        help_text="Use este campo para celebrações mensais. Exemplo: dia 13 de cada mês.",
    )
    data_especifica = models.DateField(
        "Data Específica",
        blank=True,
        null=True,
        help_text="Use para celebrações extraordinárias, como casamento ou missa de corpo presente.",
    )
    semana_do_mes = models.IntegerField(
        "Semana do Mês",
        choices=ORDEM_SEMANA,
        blank=True,
        null=True,
        help_text="Use para celebrações mensais por dia da semana. Exemplo: primeira segunda-feira do mês.",
    )
    exige_agendamento = models.BooleanField("Exige Agendamento", default=False)
    exibir_no_site = models.BooleanField("Exibir no Site", default=True)
    ativo = models.BooleanField("Ativo", default=True)

    def clean(self):
        if self.recorrencia == "semanal":
            if not self.dia:
                raise ValidationError(
                    {"dia": "Informe o dia da semana para celebrações semanais."}
                )

            if self.dia_mes:
                raise ValidationError(
                    {"dia_mes": "Para celebrações semanais, deixe o dia do mês vazio."}
                )

            if self.semana_do_mes:
                raise ValidationError(
                    {
                        "semana_do_mes": "Para celebrações semanais, deixe a semana do mês vazia."
                    }
                )

            if self.data_especifica:
                raise ValidationError(
                    {
                        "data_especifica": "Para celebrações semanais, deixe a data específica vazia."
                    }
                )

        if self.recorrencia == "mensal_dia_fixo":
            if not self.dia_mes:
                raise ValidationError(
                    {"dia_mes": "Informe o dia do mês para celebrações mensais."}
                )

            if self.dia:
                raise ValidationError(
                    {
                        "dia": "Para celebrações mensais em dia fixo, deixe o dia da semana vazio."
                    }
                )

            if self.semana_do_mes:
                raise ValidationError(
                    {
                        "semana_do_mes": "Para celebrações mensais em dia fixo, deixe a semana do mês vazia."
                    }
                )

            if self.data_especifica:
                raise ValidationError(
                    {
                        "data_especifica": "Para celebrações mensais em dia fixo, deixe a data específica vazia."
                    }
                )

        if self.recorrencia == "mensal_dia_semana":
            if not self.dia:
                raise ValidationError(
                    {"dia": "Informe o dia da semana. Exemplo: domingo."}
                )

            if not self.semana_do_mes:
                raise ValidationError(
                    {
                        "semana_do_mes": "Informe a semana do mês. Exemplo: primeiro domingo."
                    }
                )

            if self.dia_mes:
                raise ValidationError(
                    {
                        "dia_mes": "Para celebrações mensais por dia da semana, deixe o dia do mês vazio."
                    }
                )

            if self.data_especifica:
                raise ValidationError(
                    {
                        "data_especifica": "Para celebrações mensais por dia da semana, deixe a data específica vazia."
                    }
                )

        if self.recorrencia == "data_especifica":
            if not self.data_especifica:
                raise ValidationError(
                    {"data_especifica": "Informe a data específica da celebração."}
                )

            if self.dia:
                raise ValidationError(
                    {
                        "dia": "Para celebrações com data específica, deixe o dia da semana vazio."
                    }
                )

            if self.dia_mes:
                raise ValidationError(
                    {
                        "dia_mes": "Para celebrações com data específica, deixe o dia do mês vazio."
                    }
                )

            if self.semana_do_mes:
                raise ValidationError(
                    {
                        "semana_do_mes": "Para celebrações com data específica, deixe a semana do mês vazia."
                    }
                )

    @property
    def descricao_recorrencia(self):
        if self.recorrencia == "semanal":
            if self.dia:
                return self.get_dia_display()

            return "Dia da semana não informado"

        if self.recorrencia == "mensal_dia_fixo":
            if self.dia_mes:
                return f"Todo dia {self.dia_mes} " "de cada mês"

            return "Dia do mês não informado"

        if self.recorrencia == "mensal_dia_semana":
            if self.dia and self.semana_do_mes is not None:
                return (
                    f"{self.get_semana_do_mes_display()} "
                    f"{self.get_dia_display()} "
                    "de cada mês"
                )

            return "Dia da semana mensal " "não informado"

        if self.recorrencia == "data_especifica":
            if self.data_especifica:
                return "Dia " f"{self.data_especifica.strftime('%d/%m/%Y')}"

            return "Data não informada"

        return "Consultar"

    def definir_horario_fim(self):
        if not self.horario_inicio:
            self.horario_fim = None
            return

        horario_base = datetime.combine(
            datetime.today(),
            self.horario_inicio,
        )

        horario_final = horario_base + timedelta(hours=1)
        self.horario_fim = horario_final.time()

    def save(self, *args, **kwargs):
        self.definir_horario_fim()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.igreja} - {self.nome}"

    class Meta:
        verbose_name = "Tipo de Celebração"
        verbose_name_plural = "Tipos de Celebração"

        indexes = [
            models.Index(
                fields=[
                    "categoria",
                    "ativo",
                    "exibir_no_site",
                ],
                name="celebracao_cat_status_idx",
            ),
            models.Index(
                fields=[
                    "horario_inicio",
                ],
                name="celebracao_horario_idx",
            ),
            models.Index(
                fields=[
                    "recorrencia",
                    "dia",
                ],
                name="celebracao_rec_dia_idx",
            ),
        ]
