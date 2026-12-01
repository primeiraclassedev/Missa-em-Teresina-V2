import calendar
from datetime import date, timedelta

from django.db.models import Case, IntegerField, When
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from ..utils import calcular_distancia


def obter_agora_local():
    """Retorna a data e hora de acordo com o fuso horário configurado no Django."""
    agora = timezone.now()

    if timezone.is_aware(agora):
        return timezone.localtime(agora)

    return agora


def ocorrencia_ja_passou(data_ocorrencia, horario_inicio, agora):
    """Verifica se determinada ocorrência já passou."""
    if data_ocorrencia < agora.date():
        return True

    if data_ocorrencia > agora.date():
        return False

    if horario_inicio is None:
        return False

    horario_atual = agora.time().replace(tzinfo=None)
    return horario_inicio < horario_atual


def somar_meses(ano, mes, quantidade):
    """Soma meses preservando corretamente a mudança de ano."""
    indice = ano * 12 + (mes - 1) + quantidade
    novo_ano = indice // 12
    novo_mes = indice % 12 + 1
    return novo_ano, novo_mes


def obter_dia_semana_mensal(ano, mes, dia_semana, semana_do_mes):
    """
    Calcula datas como:
    - Primeira segunda-feira do mês;
    - Terceiro domingo do mês;
    - Última sexta-feira do mês.
    """
    total_dias_mes = calendar.monthrange(ano, mes)[1]

    if semana_do_mes == -1:
        ultimo_dia = date(ano, mes, total_dias_mes)
        diferenca = (ultimo_dia.weekday() - dia_semana) % 7
        return ultimo_dia - timedelta(days=diferenca)

    if semana_do_mes not in [1, 2, 3, 4, 5]:
        return None

    primeiro_dia = date(ano, mes, 1)
    diferenca = (dia_semana - primeiro_dia.weekday()) % 7
    numero_dia = 1 + diferenca + ((semana_do_mes - 1) * 7)

    if numero_dia > total_dias_mes:
        return None

    return date(ano, mes, numero_dia)


def calcular_proxima_ocorrencia(celebracao, agora=None):
    """
    Calcula a próxima data (objeto date) da celebração considerando:
    Semanal, Mensal em dia fixo, Mensal por dia da semana e Data específica.
    """
    if agora is None:
        agora = obter_agora_local()

    hoje = agora.date()

    mapa_dias = {
        "segunda": 0,
        "terca": 1,
        "quarta": 2,
        "quinta": 3,
        "sexta": 4,
        "sabado": 5,
        "domingo": 6,
    }

    if celebracao.recorrencia == "data_especifica":
        data_especifica = celebracao.data_especifica

        if not data_especifica:
            return None

        if ocorrencia_ja_passou(
            data_especifica,
            celebracao.horario_inicio,
            agora,
        ):
            return None

        return data_especifica

    if celebracao.recorrencia == "semanal":
        dia_semana = mapa_dias.get(celebracao.dia)

        if dia_semana is None:
            return None

        dias_ate_evento = (dia_semana - hoje.weekday()) % 7
        proxima_data = hoje + timedelta(days=dias_ate_evento)

        if ocorrencia_ja_passou(
            proxima_data,
            celebracao.horario_inicio,
            agora,
        ):
            proxima_data += timedelta(days=7)

        return proxima_data

    if celebracao.recorrencia == "mensal_dia_fixo":
        if not celebracao.dia_mes:
            return None

        for incremento in range(36):
            ano, mes = somar_meses(hoje.year, hoje.month, incremento)

            try:
                proxima_data = date(ano, mes, celebracao.dia_mes)
            except ValueError:
                continue

            if not ocorrencia_ja_passou(
                proxima_data,
                celebracao.horario_inicio,
                agora,
            ):
                return proxima_data

        return None

    if celebracao.recorrencia == "mensal_dia_semana":
        dia_semana = mapa_dias.get(celebracao.dia)

        if dia_semana is None or celebracao.semana_do_mes is None:
            return None

        for incremento in range(36):
            ano, mes = somar_meses(hoje.year, hoje.month, incremento)

            proxima_data = obter_dia_semana_mensal(
                ano=ano,
                mes=mes,
                dia_semana=dia_semana,
                semana_do_mes=celebracao.semana_do_mes,
            )

            if proxima_data is None:
                continue

            if not ocorrencia_ja_passou(
                proxima_data,
                celebracao.horario_inicio,
                agora,
            ):
                return proxima_data

        return None

    return None


def obter_limite(request, padrao=20, maximo=100):
    """Valida o parâmetro ?limite=."""
    valor = request.query_params.get("limite", padrao)

    try:
        valor = int(valor)
    except (TypeError, ValueError):
        raise ValidationError({"limite": "O limite deve ser um número inteiro."})

    if valor < 1:
        raise ValidationError({"limite": "O limite deve ser maior que zero."})

    return min(valor, maximo)


def ordem_dias_semana():
    return Case(
        When(dia="segunda", then=1),
        When(dia="terca", then=2),
        When(dia="quarta", then=3),
        When(dia="quinta", then=4),
        When(dia="sexta", then=5),
        When(dia="sabado", then=6),
        When(dia="domingo", then=7),
        default=8,
        output_field=IntegerField(),
    )