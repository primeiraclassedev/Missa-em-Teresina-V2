from django.db import models
from django.utils.safestring import mark_safe
from PIL import Image, ImageOps
from io import BytesIO
from pathlib import Path

from django.core.files.base import ContentFile
from django.utils.text import slugify
from datetime import date
from django.urls import reverse

import json


class Clerigo(models.Model):

    ORDEM = [
        ("DIACONO", "Diácono"),
        ("PADRE", "Padre"),
        ("BISPO", "Bispo"),
        ("ARCEBISPO", "Arcebispo"),
    ]

    STATUS_CHOICES = [
        ("ATIVO", "Ativo"),
        ("AFASTADO", "Afastado"),
        ("EMERITO", "Emérito (Aposentado)"),
        ("TRANSFERIDO", "Transferido"),
        ("FALECIDO", "Falecido"),
    ]

    # Informações Básicas
    nome = models.CharField("Nome completo", max_length=100)
    slug = models.SlugField(
        "Slug", max_length=150, unique=True, blank=True, null=True, editable=False
    )
    foto = models.ImageField(
        "Foto de Perfil", upload_to="clerigos/", blank=True, null=True
    )
    link_foto = models.URLField("Link da Foto de Perfil", blank=True, null=True)
    biografia = models.TextField("Biografia", blank=True, null=True)

    # Hierarquia e Títulos Ecclesiásticos
    grau_ordem = models.CharField("Grau da Ordem", max_length=20, choices=ORDEM)
    paroco = models.BooleanField("Pároco", default=False)
    monsenhor = models.BooleanField("Monsenhor", default=False)
    vigario_arq = models.BooleanField(
        "Vigário da Arquidiocese",
        default=False,
        help_text="Marque caso ele ocupe algum cargo de vigário na Arquidiocese somente",
    )
    oficio = models.CharField(
        "Ofício",
        max_length=150,
        blank=True,
        null=True,
        help_text="Ex: Vigário Paroquial, Chanceler, etc.",
    )
    situacao = models.CharField(
        "Situação", max_length=20, choices=STATUS_CHOICES, default="ATIVO"
    )

    # Vida Religiosa (Ordens / Congregações)
    religioso = models.BooleanField(
        "É Religioso?",
        default=False,
        help_text="Marque se pertencer a alguma Congregação/Ordem (ex: Jesuítas, Salesianos)",
    )
    ordem = models.CharField(
        "Nome da Ordem ou Congregação", max_length=100, blank=True, null=True
    )
    sigla_ordem = models.CharField(
        "Sigla da Ordem ou Congregação", max_length=50, blank=True, null=True
    )

    # Datas Importantes
    data_nasc = models.DateField("Data de Nascimento")
    data_ordenacao_diaconal = models.DateField(
        "Data de Ordenação Diaconal", blank=True, null=True
    )
    data_ordenacao_presbiteral = models.DateField(
        "Data de Ordenação Presbiteral", blank=True, null=True
    )
    data_ordenacao_episcopal = models.DateField(
        "Data de Ordenação Episcopal", blank=True, null=True
    )

    # Contatos e Redes Sociais
    email = models.EmailField("E-mail", blank=True, null=True)
    telefone = models.CharField("Telefone", max_length=15, null=True, blank=True)
    facebook = models.URLField(
        "Facebook",
        max_length=100,
        blank=True,
        null=True,
        help_text="Informe apenas o Link do Perfil.",
    )
    instagram = models.CharField(
        "Instagram",
        max_length=100,
        blank=True,
        null=True,
        help_text="Informe apenas o nome de usuário, sem @ ou URL. Exemplo: domjuarezmarques",
    )
    youtube = models.URLField(
        "YouTube", blank=True, null=True, help_text="Informe apenas o Link do Canal."
    )

    class Meta:
        verbose_name = "Clérigo"
        verbose_name_plural = "Clérigos"
        ordering = ["nome"]

    def redimensionar_imagem(self):
        if not self.foto:
            return

        img = Image.open(self.foto)
        img = ImageOps.exif_transpose(img)

        if img.mode != "RGB":
            img = img.convert("RGB")

        img = ImageOps.fit(
            img,
            (1200, 630),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.5),
        )

        buffer = BytesIO()
        img.save(buffer, format="JPEG", quality=85, optimize=True)
        buffer.seek(0)

        nome_base = Path(self.foto.name).stem
        novo_nome = f"{slugify(nome_base)}.jpg"

        self.foto.save(
            novo_nome,
            ContentFile(buffer.read()),
            save=False,
        )

    @property
    def idade(self):
        hoje = date.today()
        return (
            hoje.year
            - self.data_nasc.year
            - ((hoje.month, hoje.day) < (self.data_nasc.month, self.data_nasc.day))
        )

    @property
    def idade_ministerio(self):
        hoje = date.today()
        # Define a data base ideal baseado no grau da ordem
        if self.grau_ordem == "DIACONO" and self.data_ordenacao_diaconal:
            data_base = self.data_ordenacao_diaconal
        elif self.grau_ordem in ["BISPO", "ARCEBISPO"] and self.data_ordenacao_episcopal:
            data_base = self.data_ordenacao_presbiteral
        else:
            data_base = self.data_ordenacao_presbiteral

        if not data_base:
            return 0

        return (
            hoje.year
            - data_base.year
            - ((hoje.month, hoje.day) < (data_base.month, data_base.day))
        )

    @property
    def instagram_url(self):
        if not self.instagram:
            return None
        username = self.instagram.strip().replace("@", "")
        return f"https://instagram.com/{username}"

    def get_absolute_url(self):
        return reverse("detalhe_clerigo", kwargs={"slug": self.slug})

    def save(self, *args, **kwargs):
        if not self.slug and self.nome:
            slug_base = slugify(self.nome)
            slug_unico = slug_base
            contador = 2

            while Clerigo.objects.filter(slug=slug_unico).exists():
                slug_unico = f"{slug_base}-{contador}"
                contador += 1

            self.slug = slug_unico

        self.redimensionar_imagem()
        super().save(*args, **kwargs)

    def get_schema_json(self):
        """
        Gera os Dados Estruturados no formato Schema.org (Person) para o Clérigo.
        """
        # Define o prefixo honorífico com base na lógica que você já usa no __str__
        if self.grau_ordem in ["BISPO", "ARCEBISPO"]:
            tratamento = "Dom"
        elif self.monsenhor:
            tratamento = "Monsenhor"
        elif self.grau_ordem == "DIACONO":
            tratamento = "Diácono"
        else:
            tratamento = "Padre"

        # Estrutura base do Person
        schema = {
            "@context": "https://schema.org",
            "@type": "Person",
            "name": self.nome,
            "honorificPrefix": tratamento,
            "url": self.get_absolute_url(),
            "birthDate": self.data_nasc.strftime("%Y-%m-%d"),
        }

        # Tratamento da imagem (Prioriza o ImageField, senão usa o link alternativo)
        if self.foto:
            schema["image"] = self.foto.url
        elif self.link_foto:
            schema["image"] = self.link_foto

        # Descrição/Biografia
        if self.biografia:
            schema["description"] = self.biografia
        else:
            schema["description"] = (
                f"{self.__str__()} - Membro do clero ativo em Teresina, Piauí."
            )

        # Título do Cargo / Ofício atual
        if self.oficio:
            schema["jobTitle"] = self.oficio
        else:
            schema["jobTitle"] = self.get_grau_ordem_display()

        # Filiação à Ordem ou Congregação Religiosa
        if self.religioso and self.ordem:
            schema["affiliation"] = {
                "@type": "Organization",
                "name": self.ordem,
                "alternateName": self.sigla_ordem if self.sigla_ordem else None,
            }

        # Contatos básicos
        if self.email:
            schema["email"] = self.email
        if self.telefone:
            schema["telephone"] = self.telefone

        # Redes Sociais e links externos relevantes (sameAs)
        links_redes = []
        if self.facebook:
            links_redes.append(self.facebook)
        if self.instagram:
            links_redes.append(self.instagram_url)
        if self.youtube:
            links_redes.append(self.youtube)

        if links_redes:
            schema["sameAs"] = links_redes

        # Retorna o JSON limpo e seguro para o template
        return mark_safe(json.dumps(schema, ensure_ascii=False))

    def __str__(self):
        # Define o tratamento inicial baseado no grau ou título de Monsenhor
        if self.grau_ordem in ["BISPO", "ARCEBISPO"]:
            tratamento = "Dom"
        elif self.monsenhor:
            tratamento = "Monsenhor"
        elif self.grau_ordem == "DIACONO":
            tratamento = "Diácono"
        else:
            tratamento = "Padre"

        nome_formatado = f"{tratamento} {self.nome}"

        # Se for de ordem religiosa, adiciona a sigla no final (ex: Padre João, SJ)
        if self.religioso and self.sigla_ordem:
            nome_formatado = f"{nome_formatado}, {self.sigla_ordem}"

        return nome_formatado
