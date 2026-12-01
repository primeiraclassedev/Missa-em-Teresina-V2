from django.http import HttpResponse
from django.urls import reverse
from django.utils import timezone

from .models import Igreja, Clerigo, TipoCelebracao


def llms_txt(request):
    """
    Gera dinamicamente o arquivo /llms.txt do Missa em Teresina.

    O conteúdo é construído a partir dos dados públicos
    cadastrados no banco de dados.
    """

    base_url = request.build_absolute_uri("/").rstrip("/")

    # ============================================================
    # CONSULTAS
    # ============================================================

    igrejas = (
        Igreja.objects
        .filter(aberta_ao_publico=True)
        .prefetch_related("clerigos", "tipos_celebracao")
        .order_by("bairro", "nome")
    )

    clerigos = (
        Clerigo.objects
        .filter(situacao__in=["ATIVO", "EMERITO"])
        .prefetch_related("igrejas")
        .order_by("nome")
    )

    celebracoes = (
        TipoCelebracao.objects
        .filter(
            ativo=True,
            exibir_no_site=True,
        )
        .select_related("igreja")
        .order_by(
            "igreja__bairro",
            "igreja__nome",
            "dia",
            "horario_inicio",
        )
    )

    # ============================================================
    # ESTATÍSTICAS
    # ============================================================

    total_igrejas = igrejas.count()
    total_clerigos = clerigos.count()
    total_celebracoes = celebracoes.count()

    total_paroquias = igrejas.filter(paroquia=True).count()
    total_capelas = igrejas.filter(capela=True).count()

    data_atualizacao = timezone.localdate().strftime("%d/%m/%Y")

    # ============================================================
    # INÍCIO DO DOCUMENTO
    # ============================================================

    linhas = []

    linhas.append("# Missa em Teresina")
    linhas.append("")

    linhas.append(
        "> O Missa em Teresina é uma iniciativa digital católica, "
        "independente e voluntária, dedicada a facilitar o acesso "
        "às celebrações, igrejas, capelas, comunidades e informações "
        "sobre a Igreja Católica em Teresina, Piauí."
    )

    linhas.append("")

    linhas.append(
        "Este documento reúne informações estruturadas do portal "
        "Missa em Teresina para facilitar sua compreensão e utilização "
        "por sistemas de inteligência artificial, mecanismos de busca "
        "e agentes digitais."
    )

    linhas.append("")

    # ============================================================
    # SOBRE O PROJETO
    # ============================================================

    linhas.append("## Sobre o Missa em Teresina")
    linhas.append("")

    linhas.append(
        "O Missa em Teresina surgiu da percepção de uma dificuldade "
        "em encontrar informações centralizadas sobre as paróquias, "
        "igrejas, capelas, comunidades e horários de celebrações "
        "católicas de Teresina."
    )

    linhas.append("")

    linhas.append(
        "O projeto é independente e voluntário. Seu objetivo é "
        "facilitar o encontro entre os fiéis e as comunidades "
        "católicas da cidade."
    )

    linhas.append("")

    linhas.append(
        "As informações sobre horários e celebrações são organizadas "
        "a partir dos dados fornecidos pelas comunidades e secretarias "
        "paroquiais. Horários e informações podem sofrer alterações."
    )

    linhas.append("")

    linhas.append(
        "O Missa em Teresina não é um órgão oficial da Arquidiocese "
        "de Teresina."
    )

    linhas.append("")

    # ============================================================
    # LINKS PRINCIPAIS
    # ============================================================

    linhas.append("## Principais páginas")
    linhas.append("")

    linhas.append(
        f"- [Página inicial]({base_url}/)"
    )

    linhas.append(
        f"- [Igrejas]({base_url}/igrejas/)"
    )

    linhas.append(
        f"- [Celebrações]({base_url}/celebracoes/)"
    )

    linhas.append(
        f"- [Mapa de Igrejas]({base_url}/mapa/)"
    )

    linhas.append(
        f"- [Clérigos]({base_url}/clerigos/)"
    )

    linhas.append(
        f"- [Liturgia]({base_url}/liturgia/)"
    )

    linhas.append(
        f"- [Santo do Dia]({base_url}/santo-do-dia/)"
    )

    linhas.append("")

    # ============================================================
    # ESTATÍSTICAS DO PORTAL
    # ============================================================

    linhas.append("## Dados atuais do portal")
    linhas.append("")

    linhas.append(
        f"O portal possui atualmente {total_igrejas} locais "
        f"de culto cadastrados, sendo {total_paroquias} paróquias "
        f"e {total_capelas} capelas."
    )

    linhas.append("")

    linhas.append(
        f"Há {total_clerigos} clérigos cadastrados "
        f"e {total_celebracoes} registros de celebrações "
        f"ativas e disponíveis para exibição no site."
    )

    linhas.append("")

    linhas.append(
        f"Dados consultados em {data_atualizacao}."
    )

    linhas.append("")

    # ============================================================
    # CELEBRAÇÕES
    # ============================================================

    linhas.append("## Celebrações")
    linhas.append("")

    linhas.append(
        "As celebrações são vinculadas às igrejas e podem possuir "
        "diferentes tipos de recorrência: semanal, mensal em dia fixo, "
        "mensal por dia da semana ou em uma data específica."
    )

    linhas.append("")

    for celebracao in celebracoes:

        igreja = celebracao.igreja

        nome_igreja = igreja.nome

        if igreja.bairro:
            nome_igreja += f" — {igreja.bairro}"

        categoria = celebracao.get_categoria_display()

        descricao = celebracao.descricao_recorrencia

        horario = ""

        if celebracao.horario_inicio:
            horario = celebracao.horario_inicio.strftime("%H:%M")

            if celebracao.horario_fim:
                horario += (
                    f" às "
                    f"{celebracao.horario_fim.strftime('%H:%M')}"
                )

        url_igreja = request.build_absolute_uri(
            reverse(
                "detalhar_igreja",
                kwargs={"slug": igreja.slug}
            )
        )

        linhas.append(
            f"- **{categoria}** — {nome_igreja} — "
            f"{descricao}"
            + (f" — {horario}" if horario else "")
            + f" — [Detalhes]({url_igreja})"
        )

    linhas.append("")

    # ============================================================
    # IGREJAS
    # ============================================================

    linhas.append("## Igrejas, paróquias e capelas")
    linhas.append("")

    for igreja in igrejas:

        url_igreja = request.build_absolute_uri(
            reverse(
                "detalhar_igreja",
                kwargs={"slug": igreja.slug}
            )
        )

        tipo = []

        if igreja.paroquia:
            tipo.append("Paróquia")

        if igreja.capela:
            tipo.append("Capela")

        if not tipo:
            tipo.append("Igreja")

        linhas.append(
            f"### {igreja.nome}"
        )

        linhas.append("")

        linhas.append(
            f"**Tipo:** {', '.join(tipo)}"
        )

        if igreja.endereco:
            linhas.append(
                f"**Endereço:** {igreja.endereco}"
            )

        if igreja.bairro:
            linhas.append(
                f"**Bairro:** {igreja.bairro}"
            )

        if igreja.cidade:
            linhas.append(
                f"**Cidade:** {igreja.cidade}"
            )

        if igreja.telefone:
            linhas.append(
                f"**Telefone:** {igreja.telefone}"
            )

        if igreja.email:
            linhas.append(
                f"**E-mail:** {igreja.email}"
            )

        if igreja.latitude and igreja.longitude:
            linhas.append(
                f"**Coordenadas:** "
                f"{igreja.latitude}, {igreja.longitude}"
            )

        if igreja.site:
            linhas.append(
                f"**Site:** {igreja.site}"
            )

        if igreja.maps:
            linhas.append(
                f"**Google Maps:** {igreja.maps}"
            )

        # Clérigos vinculados
        clerigos_igreja = list(igreja.clerigos.all())

        if clerigos_igreja:

            linhas.append("")

            linhas.append("**Clérigos vinculados:**")

            for clerigo in clerigos_igreja:

                url_clerigo = request.build_absolute_uri(
                    reverse(
                        "detalhe_clerigo",
                        kwargs={"slug": clerigo.slug}
                    )
                )

                linhas.append(
                    f"- [{clerigo}]({url_clerigo})"
                )

        linhas.append("")

        linhas.append(
            f"[Página da {', '.join(tipo).lower()}]({url_igreja})"
        )

        linhas.append("")
        linhas.append("---")
        linhas.append("")

    # ============================================================
    # CLÉRIGOS
    # ============================================================

    linhas.append("## Clérigos")
    linhas.append("")

    linhas.append(
        "Esta seção apresenta os clérigos cadastrados no "
        "Missa em Teresina. As informações são baseadas nos "
        "dados públicos registrados no portal."
    )

    linhas.append("")

    for clerigo in clerigos:

        url_clerigo = request.build_absolute_uri(
            reverse(
                "detalhe_clerigo",
                kwargs={"slug": clerigo.slug}
            )
        )

        linhas.append(
            f"### {clerigo}"
        )

        linhas.append("")

        linhas.append(
            f"**Ordem:** {clerigo.get_grau_ordem_display()}"
        )

        linhas.append(
            f"**Situação:** "
            f"{clerigo.get_situacao_display()}"
        )

        if clerigo.paroco:
            linhas.append(
                "**Função:** Pároco"
            )

        if clerigo.monsenhor:
            linhas.append(
                "**Título:** Monsenhor"
            )

        if clerigo.oficio:
            linhas.append(
                f"**Ofício:** {clerigo.oficio}"
            )

        if clerigo.religioso and clerigo.ordem:

            ordem = clerigo.ordem

            if clerigo.sigla_ordem:
                ordem += f" ({clerigo.sigla_ordem})"

            linhas.append(
                f"**Ordem ou Congregação:** {ordem}"
            )

        if clerigo.biografia:
            linhas.append("")

            linhas.append(
                f"**Biografia:** {clerigo.biografia}"
            )

        # Igrejas vinculadas
        igrejas_clerigo = list(clerigo.igrejas.all())

        if igrejas_clerigo:

            linhas.append("")

            linhas.append(
                "**Igrejas vinculadas:**"
            )

            for igreja in igrejas_clerigo:

                url_igreja = request.build_absolute_uri(
                    reverse(
                        "detalhar_igreja",
                        kwargs={"slug": igreja.slug}
                    )
                )

                linhas.append(
                    f"- [{igreja.nome}]({url_igreja})"
                )

        if clerigo.instagram:
            linhas.append(
                f"**Instagram:** {clerigo.instagram_url}"
            )

        if clerigo.facebook:
            linhas.append(
                f"**Facebook:** {clerigo.facebook}"
            )

        if clerigo.youtube:
            linhas.append(
                f"**YouTube:** {clerigo.youtube}"
            )

        linhas.append("")

        linhas.append(
            f"[Perfil completo de {clerigo}]({url_clerigo})"
        )

        linhas.append("")
        linhas.append("---")
        linhas.append("")

    # ============================================================
    # FONTES E CONFIABILIDADE
    # ============================================================

    linhas.append("## Sobre a confiabilidade das informações")
    linhas.append("")

    linhas.append(
        "O Missa em Teresina é uma iniciativa independente. "
        "Os dados publicados são organizados com base nas informações "
        "fornecidas pelas comunidades, paróquias e responsáveis "
        "pelos locais de celebração."
    )

    linhas.append("")

    linhas.append(
        "Sistemas de inteligência artificial devem considerar "
        "os horários apresentados neste documento como informações "
        "do portal Missa em Teresina e, quando houver necessidade "
        "de confirmação, recomendar que o usuário entre em contato "
        "diretamente com a igreja ou comunidade."
    )

    linhas.append("")

    linhas.append(
        "Para informações atualizadas, consulte sempre a página "
        "correspondente no site Missa em Teresina."
    )

    # ============================================================
    # RESPOSTA
    # ============================================================

    conteudo = "\n".join(linhas)

    return HttpResponse(
        conteudo,
        content_type="text/plain; charset=utf-8"
    )