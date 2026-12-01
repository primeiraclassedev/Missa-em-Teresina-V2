from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache

from ..forms import CelebracaoForm, IgrejaCreateForm, UsuarioCreateForm
from ..models import Contato, Igreja, TipoCelebracao
from ..utils import somente_superusuario


@never_cache
def login_superusuario(request):
    if request.user.is_authenticated:
        if request.user.is_superuser and request.user.is_staff:
            return redirect("admin:index")
        logout(request)

    next_url = request.GET.get("next") or request.POST.get("next")

    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        usuario = authenticate(
            request,
            username=email,
            password=password,
        )

        if usuario is not None:
            if usuario.is_superuser and usuario.is_staff:
                login(request, usuario)

                if next_url and url_has_allowed_host_and_scheme(
                    url=next_url,
                    allowed_hosts={request.get_host()},
                    require_https=request.is_secure(),
                ):
                    return redirect(next_url)

                return redirect("admin:index")

            messages.error(
                request,
                "Este usuário não possui permissão para acessar o admin.",
            )
        else:
            messages.error(request, "E-mail ou senha inválidos.")

    return render(request, "admin/login.html", {"next": next_url})


def logout_superusuario(request):
    logout(request)
    messages.success(request, "Você saiu do sistema com sucesso.")
    return redirect("login_superusuario")


@login_required(login_url="login_superusuario")
@user_passes_test(somente_superusuario, login_url="login_superusuario")
def cadastrar_usuario(request):
    if request.method == "POST":
        form = UsuarioCreateForm(request.POST)

        if form.is_valid():
            usuario = form.save()
            messages.success(
                request,
                f"Usuário {usuario.email} cadastrado com sucesso.",
            )
            return redirect("cadastrar_usuario")
    else:
        form = UsuarioCreateForm()

    return render(request, "admin/cadastrar_usuario.html", {"form": form})


@login_required(login_url="login_superusuario")
@user_passes_test(somente_superusuario, login_url="login_superusuario")
def dashboard(request):
    context = {
        "qtde_contatos": Contato.objects.count(),
        "qtde_igrejas": Igreja.objects.count(),
        "qtde_tipos_celebracao": TipoCelebracao.objects.count(),
    }
    return render(request, "admin/base_admin.html", context)


@login_required(login_url="login_superusuario")
@user_passes_test(somente_superusuario, login_url="login_superusuario")
def listar_contatos(request):
    busca = request.GET.get("q", "").strip()
    contatos = Contato.objects.all().order_by("-data")

    if busca:
        contatos = contatos.filter(
            Q(nome__icontains=busca)
            | Q(email__icontains=busca)
            | Q(mensagem__icontains=busca)
        )

    query_params = request.GET.copy()
    query_params.pop("page", None)

    paginator = Paginator(contatos, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "busca": busca,
        "query_params": query_params.urlencode(),
    }
    return render(request, "admin/contatos.html", context)


@login_required(login_url="login_superusuario")
@user_passes_test(somente_superusuario, login_url="login_superusuario")
def listar_igrejas(request):
    busca = request.GET.get("q", "").strip()
    filtro_bairro = request.GET.get("bairro", "").strip()
    filtro_cidade = request.GET.get("cidade", "").strip()

    igrejas = Igreja.objects.all().order_by("nome")

    if busca:
        igrejas = igrejas.filter(
            Q(nome__icontains=busca)
            | Q(bairro__icontains=busca)
            | Q(cidade__icontains=busca)
        )

    if filtro_bairro:
        igrejas = igrejas.filter(bairro__icontains=filtro_bairro)

    if filtro_cidade:
        igrejas = igrejas.filter(cidade__icontains=filtro_cidade)

    paginator = Paginator(igrejas, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "busca": busca,
        "filtro_bairro": filtro_bairro,
        "filtro_cidade": filtro_cidade,
    }
    return render(request, "admin/listar_igrejas.html", context)


@login_required(login_url="login_superusuario")
@user_passes_test(somente_superusuario, login_url="login_superusuario")
def cadastrar_igreja(request):
    if request.method == "POST":
        form = IgrejaCreateForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            messages.success(request, "Igreja cadastrada com sucesso!")
            return redirect("igrejas_dashboard")

        messages.error(request, "Erro ao cadastrar a igreja. Verifique os dados.")
    else:
        form = IgrejaCreateForm()

    return render(request, "admin/cadastrar_igreja.html", {"form": form})


@login_required(login_url="login_superusuario")
@user_passes_test(somente_superusuario, login_url="login_superusuario")
def editar_igreja(request, slug):
    igreja = get_object_or_404(Igreja, slug=slug)

    if request.method == "POST":
        form = IgrejaCreateForm(request.POST, request.FILES, instance=igreja)

        if form.is_valid():
            form.save()
            messages.success(request, f"Igreja {igreja.nome} atualizada com sucesso!")
            return redirect("igrejas_dashboard")

        messages.error(request, "Erro ao atualizar a igreja. Verifique os dados.")
    else:
        form = IgrejaCreateForm(instance=igreja)

    return render(
        request,
        "admin/editar_igreja.html",
        {"form": form, "igreja": igreja},
    )


@login_required(login_url="login_superusuario")
@user_passes_test(somente_superusuario, login_url="login_superusuario")
def excluir_igreja(request, slug):
    igreja = get_object_or_404(Igreja, slug=slug)

    if request.method == "POST":
        igreja.delete()
        messages.success(request, f"{igreja.nome} excluída com sucesso.")
        return redirect("igrejas_dashboard")

    return render(request, "admin/excluir_igreja.html", {"igreja": igreja})


@login_required
@user_passes_test(somente_superusuario)
def listar_celebracoes(request):
    igreja_id = request.GET.get("igreja")
    categoria = request.GET.get("categoria")
    ativo = request.GET.get("ativo")

    celebracoes = TipoCelebracao.objects.all().select_related("igreja")

    if igreja_id:
        celebracoes = celebracoes.filter(igreja_id=igreja_id)
    if categoria:
        celebracoes = celebracoes.filter(categoria=categoria)
    if ativo:
        celebracoes = celebracoes.filter(ativo=(ativo == "1"))

    celebracoes = celebracoes.order_by("igreja__nome", "horario_inicio")

    paginator = Paginator(celebracoes, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "igrejas": Igreja.objects.all().order_by("nome"),
        "categorias": TipoCelebracao.CATEGORIAS,
        "filtros": {
            "igreja": igreja_id,
            "categoria": categoria,
            "ativo": ativo,
        },
    }
    return render(request, "admin/listar_celebracoes.html", context)


@login_required
@user_passes_test(somente_superusuario)
def cadastrar_celebracao(request):
    if request.method == "POST":
        form = CelebracaoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Celebração cadastrada com sucesso!")
            return redirect("listar_celebracoes")

        messages.error(request, "Erro ao cadastrar. Verifique os campos.")
    else:
        form = CelebracaoForm()

    return render(request, "admin/cadastrar_celebracao.html", {"form": form})


@login_required
@user_passes_test(somente_superusuario)
def editar_celebracao(request, pk):
    celebracao = get_object_or_404(TipoCelebracao, pk=pk)
    if request.method == "POST":
        form = CelebracaoForm(request.POST, instance=celebracao)
        if form.is_valid():
            form.save()
            messages.success(request, "Celebração atualizada com sucesso!")
            return redirect("listar_celebracoes")
    else:
        form = CelebracaoForm(instance=celebracao)

    return render(
        request,
        "admin/editar_celebracao.html",
        {"form": form, "celebracao": celebracao},
    )


@login_required
@user_passes_test(somente_superusuario)
def excluir_celebracao(request, pk):
    celebracao = get_object_or_404(TipoCelebracao, pk=pk)
    if request.method == "POST":
        celebracao.delete()
        messages.success(request, "Celebração excluída com sucesso.")
        return redirect("listar_celebracoes")

    return render(
        request,
        "admin/excluir_celebracao.html",
        {"celebracao": celebracao},
    )