from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from ..models import Clerigo
from ..seo import build_seo


def sacerdotes(request):
    busca = request.GET.get("q", "").strip()
    clerigos = Clerigo.objects.all().order_by("nome")
    existem_clerigos = clerigos.exists()

    seo = build_seo(
        request,
        title="Sacerdotes em Teresina - Missa em Teresina",
        description="Encontre a lista de Sacerdotes de Teresina, informações e confira as comunidades em que eles celebram.",
        keywords="sacerdotes em teresina, padres de teresina, lista de padres, igrejas em teresina, paróquias em teresina, clero de teresina",
        canonical_url="/sacerdotes/",
        og_type="website",
    )

    if busca:
        clerigos = clerigos.filter(nome__icontains=busca)

    paginator = Paginator(clerigos, 9)
    page_obj = paginator.get_page(request.GET.get("page"))

    mensagem = None
    if not existem_clerigos:
        mensagem = "Nenhum clérigo cadastrado até o momento."
    elif busca and not clerigos.exists():
        mensagem = f"Nenhum clérigo encontrado para a busca: {busca}"

    context = {
        "page_obj": page_obj,
        "busca": busca,
        "mensagem": mensagem,
        "existem_clerigos": existem_clerigos,
        "seo": seo,
    }

    return render(request, "public/listar_padres.html", context)


def detalhe_clerigo(request, slug):
    clerigo = get_object_or_404(
        Clerigo.objects.prefetch_related("igrejas"),
        slug=slug,
    )

    seo = build_seo(
        request,
        title=f"{clerigo.nome} - Missa em Teresina",
        description=f"Veja horários de missas, endereço, localização e informações do {clerigo.nome} em Teresina.",
        keywords=f"{clerigo.nome}, missa em {clerigo.nome}, horários de missa em Teresina, igreja católica em Teresina",
        canonical_url=request.path,
        image=clerigo.foto if clerigo.foto else None,
        og_type="website",
    )

    context = {
        "clerigo": clerigo,
        "seo": seo,
    }

    return render(request, "public/detalhe_padre.html", context)