from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET

from ..models import Contato, Igreja, TipoCelebracao
from ..seo import build_seo
from ..utils import (
    calcular_proxima_ocorrencia,
    formatar_horario,
    obter_ip_usuario,
    obter_label_data,
)


def home(request):
    agora = timezone.localtime(timezone.now())
    total_igrejas = Igreja.objects.count()
    total_celebracoes = TipoCelebracao.objects.count()

    seo = build_seo(
        request,
        title="Missa em Teresina - Encontre sua celebração",
        description="Encontre horários de missas, igrejas, confissões e celebrações católicas em Teresina.",
        keywords="missa em teresina, horários de missa, igrejas em teresina, celebração católica, paróquias em teresina",
        canonical_url="/",
        og_type="website",
    )

    celebracoes_qs = (
        TipoCelebracao.objects
        .filter(
            ativo=True,
            exibir_no_site=True,
            igreja__aberta_ao_publico=True,
            categoria__in=["missa", "missa_votiva"],
        )
        .select_related("igreja")
    )

    missas_calculadas = []

    for celebracao in celebracoes_qs:
        proxima_data = calcular_proxima_ocorrencia(celebracao)

        if not proxima_data:
            continue

        missas_calculadas.append({
            "celebracao": celebracao,
            "igreja": celebracao.igreja,
            "proxima_data": proxima_data,
            "label_data": obter_label_data(proxima_data, agora),
            "horario": formatar_horario(celebracao.horario_inicio),
        })

    missas_calculadas.sort(
        key=lambda item: (
            item["proxima_data"],
            item["igreja"].nome.lower(),
        )
    )

    proximas_missas = []
    igrejas_adicionadas = set()

    for item in missas_calculadas:
        igreja_id = item["igreja"].id

        if igreja_id in igrejas_adicionadas:
            continue

        proximas_missas.append(item)
        igrejas_adicionadas.add(igreja_id)

        if len(proximas_missas) == 3:
            break

    context = {
        "proximas_missas": proximas_missas,
        "total_igrejas": total_igrejas,
        "total_celebracoes": total_celebracoes,
        "tem_igrejas": total_igrejas > 0,
        "tem_celebracoes": total_celebracoes > 0,
        "seo": seo,
    }

    if request.method == "POST":
        nome = request.POST.get("nome")
        email = request.POST.get("email")
        telefone = request.POST.get("telefone")
        mensagem = request.POST.get("mensagem")

        if not nome or not email or not mensagem:
            messages.error(
                request,
                "Preencha nome, e-mail e mensagem para enviar o contato.",
            )
            return redirect("home")

        Contato.objects.create(
            nome=nome,
            email=email,
            telefone=telefone,
            mensagem=mensagem,
            ip_contato=obter_ip_usuario(request),
        )

        messages.success(
            request,
            "Mensagem enviada com sucesso! Obrigado pelo contato.",
        )
        return redirect("home")

    return render(request, "base.html", context)


def contato(request):
    seo = build_seo(
        request,
        title="Contato - Missa em Teresina",
        description="Entre em contato conosco para dúvidas, sugestões ou informações sobre as celebrações católicas em Teresina.",
        keywords="missa em teresina, horários de missa, igrejas em teresina, celebração católica, paróquias em teresina",
        canonical_url="/contato/",
        og_type="website",
    )

    if request.method == "POST":
        nome = request.POST.get("nome")
        email = request.POST.get("email")
        telefone = request.POST.get("telefone")
        mensagem = request.POST.get("mensagem")

        Contato.objects.create(
            nome=nome,
            email=email,
            telefone=telefone,
            mensagem=mensagem,
            ip_contato=obter_ip_usuario(request),
        )

        messages.success(
            request,
            "Mensagem enviada com sucesso! Obrigado pelo contato.",
        )
        return redirect("contato")

    return render(request, "public/contato.html", {"seo": seo})


def quem_somos(request):
    seo = build_seo(
        request,
        title="Quem Somos - Missa em Teresina",
        description="Saiba mais sobre a missa em Teresina e nossa comunidade católica.",
        keywords="missa em teresina, igrejas em teresina, paróquias em teresina, Oliver César Vieira Mesquita, Isaque Abraão de Sousa Santos, Johny William Pereira de Sousa",
        canonical_url="/quem-somos/",
        og_type="website",
    )

    return render(request, "public/quem_somos.html", {"seo": seo})


def retiro_efata(request):
    return render(request, "retiro_efata/index.html")


@require_GET
def robots_txt(request):
    lines = [
        "User-agent: *",
        "Disallow: /admin/",
        "Disallow: /api/",
        "",
        "Disallow: /dashboard/",
        "Disallow: /login/",
        "Disallow: /logout/",
        "Sitemap: https://www.missaemteresina.com.br/sitemap.xml",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")