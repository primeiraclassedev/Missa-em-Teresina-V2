import calendar
from datetime import date, datetime, time, timedelta

from django.conf import settings
from django.db.models import Q
from django.utils import timezone

DIAS_MAP = {
    "segunda": 0,
    "terca": 1,
    "quarta": 2,
    "quinta": 3,
    "sexta": 4,
    "sabado": 5,
    "domingo": 6,
}

DIAS_POR_NUMERO = {numero: dia for dia, numero in DIAS_MAP.items()}


def formatar_horario(horario):
    if not horario:
        return "Consultar"

    if horario.minute == 0:
        return horario.strftime("%Hh")

    return horario.strftime("%Hh%M")


def obter_descricao_recorrencia(celebracao, proximo_dt=None):
    if celebracao.recorrencia == "semanal":
        return celebracao.get_dia_display() if celebracao.dia else "Consultar"

    if celebracao.recorrencia == "mensal_dia_fixo":
        if celebracao.dia_mes:
            return f"Todo dia {celebracao.dia_mes} de cada mês"
        return "Dia do mês não informado"

    if celebracao.recorrencia == "data_especifica":
        data_base = proximo_dt.date() if proximo_dt else celebracao.data_especifica
        if data_base:
            return f"Dia {data_base.strftime('%d/%m/%Y')}"
        return "Data não informada"

    if celebracao.recorrencia == "mensal_dia_semana":
        if celebracao.dia and celebracao.semana_do_mes:
            return (
                f"{celebracao.get_semana_do_mes_display()} "
                f"{celebracao.get_dia_display()} de cada mês"
            )
        return "Dia da semana mensal não informado"

    return "Consultar"


def combinar_data_horario(data_celebracao, horario_celebracao):
    if not data_celebracao:
        return None

    horario_celebracao = horario_celebracao or time(23, 59)
    data_hora = datetime.combine(data_celebracao, horario_celebracao)

    if settings.USE_TZ and timezone.is_naive(data_hora):
        data_hora = timezone.make_aware(
            data_hora,
            timezone.get_current_timezone(),
        )

    return timezone.localtime(data_hora)


def calcular_proxima_ocorrencia_semanal(celebracao, agora):
    if not celebracao.dia:
        return None

    dia_alvo = DIAS_MAP.get(celebracao.dia)
    if dia_alvo is None:
        return None

    dia_atual = agora.weekday()
    dias_diff = (dia_alvo - dia_atual) % 7

    proxima_data = agora.date() + timedelta(days=dias_diff)
    proximo_dt = combinar_data_horario(proxima_data, celebracao.horario_inicio)

    if proximo_dt and proximo_dt <= agora:
        proxima_data = proxima_data + timedelta(days=7)
        proximo_dt = combinar_data_horario(proxima_data, celebracao.horario_inicio)

    return proximo_dt


def calcular_proxima_ocorrencia_mensal(celebracao, agora):
    if not celebracao.dia_mes:
        return None

    hoje = agora.date()

    for incremento_mes in range(0, 24):
        mes_base = hoje.month - 1 + incremento_mes
        ano = hoje.year + mes_base // 12
        mes = mes_base % 12 + 1

        ultimo_dia_mes = calendar.monthrange(ano, mes)[1]
        if celebracao.dia_mes > ultimo_dia_mes:
            continue

        proxima_data = date(ano, mes, celebracao.dia_mes)
        proximo_dt = combinar_data_horario(proxima_data, celebracao.horario_inicio)

        if proximo_dt and proximo_dt > agora:
            return proximo_dt

    return None


def calcular_proxima_ocorrencia_data_especifica(celebracao, agora):
    if not celebracao.data_especifica:
        return None

    proximo_dt = combinar_data_horario(
        celebracao.data_especifica,
        celebracao.horario_inicio,
    )

    if not proximo_dt or proximo_dt <= agora:
        return None

    return proximo_dt


def calcular_proxima_ocorrencia(celebracao, agora=None):
    agora = agora or timezone.localtime(timezone.now())

    if celebracao.recorrencia == "semanal":
        return calcular_proxima_ocorrencia_semanal(celebracao, agora)

    if celebracao.recorrencia == "mensal_dia_fixo":
        return calcular_proxima_ocorrencia_mensal(celebracao, agora)

    if celebracao.recorrencia == "data_especifica":
        return calcular_proxima_ocorrencia_data_especifica(celebracao, agora)

    return None


def obter_data_mensal_por_dia_semana(
    ano,
    mes,
    numero_dia_semana,
    semana_do_mes,
):
    """
    Retorna a data correspondente a uma recorrência mensal por dia da semana.
    """
    ultimo_dia_mes = calendar.monthrange(ano, mes)[1]

    if semana_do_mes == -1:
        data_encontrada = date(ano, mes, ultimo_dia_mes)
        while data_encontrada.weekday() != numero_dia_semana:
            data_encontrada -= timedelta(days=1)
        return data_encontrada

    primeiro_dia_mes = date(ano, mes, 1)
    diferenca_dias = (numero_dia_semana - primeiro_dia_mes.weekday()) % 7
    numero_dia_mes = 1 + diferenca_dias + ((semana_do_mes - 1) * 7)

    if numero_dia_mes > ultimo_dia_mes:
        return None

    return date(ano, mes, numero_dia_mes)


def calcular_proxima_ocorrencia_mensal_dia_semana(celebracao, agora):
    """Calcula a próxima ocorrência para recorrência mensal_dia_semana."""
    if not celebracao.dia or celebracao.semana_do_mes is None:
        return None

    numero_dia_semana = DIAS_MAP.get(celebracao.dia)
    if numero_dia_semana is None:
        return None

    hoje = agora.date()

    for incremento_mes in range(24):
        mes_base = hoje.month - 1 + incremento_mes
        ano = hoje.year + (mes_base // 12)
        mes = (mes_base % 12) + 1

        data_ocorrencia = obter_data_mensal_por_dia_semana(
            ano=ano,
            mes=mes,
            numero_dia_semana=numero_dia_semana,
            semana_do_mes=celebracao.semana_do_mes,
        )

        if not data_ocorrencia:
            continue

        proximo_dt = combinar_data_horario(
            data_ocorrencia,
            celebracao.horario_inicio,
        )

        if proximo_dt and proximo_dt > agora:
            return proximo_dt

    return None


def calcular_proxima_ocorrencia_completa(celebracao, agora):
    if celebracao.recorrencia == "mensal_dia_semana":
        return calcular_proxima_ocorrencia_mensal_dia_semana(celebracao, agora)

    return calcular_proxima_ocorrencia(celebracao, agora)


def obter_label_data(proximo_dt, agora=None):
    agora = agora or timezone.localtime(timezone.now())

    data_proxima = proximo_dt.date()
    hoje = agora.date()
    amanha = hoje + timedelta(days=1)

    if data_proxima == hoje:
        return "Hoje"

    if data_proxima == amanha:
        return "Amanhã"

    return proximo_dt.strftime("%d/%m")


def get_ordem_extenso(self):
    if not self.dia or self.semana_do_mes is None:
        return ""

    dia_str = self.get_dia_display()
    feminino = "-feira" in dia_str.lower()

    ordens = {
        1: ("Primeira", "Primeiro"),
        2: ("Segunda", "Segundo"),
        3: ("Terceira", "Terceiro"),
        4: ("Quarta", "Quarto"),
        5: ("Quinta", "Quinto"),
        -1: ("Última", "Último"),
    }

    feminino_txt, masculino_txt = ordens.get(self.semana_do_mes, ("", ""))
    return feminino_txt if feminino else masculino_txt


def calcular_semana_do_mes(data):
    """Retorna se a data está na 1ª, 2ª, 3ª, 4ª ou 5ª ocorrência daquele dia no mês."""
    return ((data.day - 1) // 7) + 1


def eh_ultima_ocorrencia_do_dia_no_mes(data):
    """Verifica se aquela data é a última ocorrência daquele dia da semana no mês."""
    proxima_semana = data + timedelta(days=7)
    return proxima_semana.month != data.month


def obter_proxima_data_por_dia(data_inicial, dia):
    """Retorna a próxima data correspondente ao dia escolhido."""
    numero_dia = DIAS_MAP.get(dia)
    if numero_dia is None:
        return data_inicial

    diferenca = (numero_dia - data_inicial.weekday()) % 7
    return data_inicial + timedelta(days=diferenca)


def obter_filtro_para_data(data_referencia):
    """Retorna um Q que identifica todas as celebrações na data informada."""
    dia = DIAS_POR_NUMERO[data_referencia.weekday()]
    semana_do_mes = calcular_semana_do_mes(data_referencia)

    filtro_mensal_dia_semana = Q(
        recorrencia="mensal_dia_semana",
        dia=dia,
        semana_do_mes=semana_do_mes,
    )

    if eh_ultima_ocorrencia_do_dia_no_mes(data_referencia):
        filtro_mensal_dia_semana |= Q(
            recorrencia="mensal_dia_semana",
            dia=dia,
            semana_do_mes=-1,
        )

    return (
        Q(recorrencia="semanal", dia=dia)
        | Q(recorrencia="mensal_dia_fixo", dia_mes=data_referencia.day)
        | filtro_mensal_dia_semana
        | Q(recorrencia="data_especifica", data_especifica=data_referencia)
    )


def adicionar_dados_da_ocorrencia(celebracao, proximo_dt, agora):
    """Adiciona dados calculados ao objeto para uso no template."""
    celebracao.proximo_dt = proximo_dt
    celebracao.label_data = obter_label_data(proximo_dt, agora)
    celebracao.descricao_recorrencia_calculada = obter_descricao_recorrencia(
        celebracao,
        proximo_dt,
    )
    return celebracao