from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.core.files.base import ContentFile
from django.utils.safestring import mark_safe

from PIL import Image, ImageOps
from io import BytesIO
from pathlib import Path

import json

from ..utils import expandir_e_extrair
from ..models import Clerigo


class Igreja(models.Model):
    nome = models.CharField("Nome da Igreja", max_length=150)
    endereco = models.CharField("Endereço", max_length=255)
    bairro = models.CharField("Bairro", max_length=100, blank=True, null=True)
    cidade = models.CharField("Cidade", max_length=100)
    paroquia = models.BooleanField("Paróquia", default=False)
    capela = models.BooleanField("Capela", default=False)
    aberta_ao_publico = models.BooleanField("Aberta ao Público", default=True)
    # exibir_no_site = models.BooleanField("Exibir no Site", default=True)

    latitude = models.FloatField("Latitude", blank=True, null=True)
    longitude = models.FloatField("Longitude", blank=True, null=True)

    sacerdotes = models.CharField("Sacerdotes", max_length=255, blank=True, null=True)
    clerigos = models.ManyToManyField(
        Clerigo,
        verbose_name="Clérigos",
        related_name="igrejas",
        blank=True,
        help_text="Selecione um ou mais clérigos vinculados a esta igreja.",
    )
    telefone = models.CharField("Telefones", max_length=255, blank=True, null=True)
    imagem = models.ImageField("Imagem", upload_to="igrejas/", blank=True, null=True)
    email = models.EmailField("Email", blank=True, null=True, max_length=100)
    site = models.URLField(
        "Site",
        blank=True,
        null=True,
        max_length=100,
        help_text="Informe apenas o Link do Site.",
    )
    facebook = models.URLField(
        "Facebook",
        max_length=100,
        blank=True,
        null=True,
        help_text="Informe apenas Link do Perfil.",
    )
    instagram = models.CharField(
        "Instagram",
        max_length=100,
        blank=True,
        null=True,
        help_text="Informe apenas o nome de usuário, sem @ ou URL. Exemplo: paroquia_fatima",
    )
    youtube = models.URLField(
        "YouTube", blank=True, null=True, help_text="Informe apenas o Link do Canal."
    )
    maps = models.URLField(
        "Google Maps",
        blank=True,
        null=True,
        help_text="Cole aqui o link do Google Maps para a localização da igreja. Exemplo: https://www.google.com/maps/place/Igreja+Exemplo/@-5.123456,-42.123456,17z",
    )

    slug = models.SlugField(
        "Slug", max_length=150, unique=True, blank=True, null=True, editable=False
    )

    contato_whatsapp = models.CharField(
        "Contato WhatsApp",
        max_length=20,
        blank=True,
        null=True,
        help_text="Escreva o DDD e o telefone tudo junto, sem espaços ou caracteres. Exemplo: 86912345678",
    )

    def __str__(self):
        if self.paroquia or self.capela:
            return f"{self.nome} - {self.bairro}"

        return f"Igreja {self.nome} - {self.bairro}"

    def obter_coordenadas(self):
        if not self.maps:
            return False

        try:
            lat, lon = expandir_e_extrair(self.maps)

            if lat is None or lon is None:
                return False

            latitude = float(lat)
            longitude = float(lon)
        except (TypeError, ValueError):
            return False

        self.latitude = latitude
        self.longitude = longitude
        return True

    @property
    def link_instagram(self):
        if self.instagram:
            return f"https://www.instagram.com/{self.instagram}/"

        return None

    @property
    def link_whatsapp(self):
        if self.contato_whatsapp:
            return f"https://wa.me/{self.contato_whatsapp}"

        return None

    def get_absolute_url(self):
        return reverse("detalhar_igreja", kwargs={"slug": self.slug})

    def redimensionar_imagem(self):
        if not self.imagem:
            return

        img = Image.open(self.imagem)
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

        nome_base = Path(self.imagem.name).stem
        novo_nome = f"{slugify(nome_base)}.jpg"

        self.imagem.save(
            novo_nome,
            ContentFile(buffer.read()),
            save=False,
        )

    def get_schema_json(self):
        """
        Gera o dicionário no formato Schema.org (PlaceOfWorship) para a igreja.
        """
        # Mapeamento dos dias da semana do seu model para o padrão Schema.org
        mapa_dias = {
            "segunda": "Monday",
            "terca": "Tuesday",
            "quarta": "Wednesday",
            "quinta": "Thursday",
            "sexta": "Friday",
            "sabado": "Saturday",
            "domingo": "Sunday",
        }

        # Estrutura base do JSON-LD
        schema = {
            "@context": "https://schema.org",
            "@type": "PlaceOfWorship",
            "name": self.nome,
            "description": f"Horários de missas e celebrações na {self.nome} - Bairro {self.bairro}, {self.cidade}-PI.",
            "url": self.get_absolute_url(),
            "address": {
                "@type": "PostalAddress",
                "streetAddress": self.endereco,
                "addressLocality": self.cidade,
                "addressRegion": "PI",
                "addressCountry": "BR",
            },
        }

        # Adiciona imagem se houver
        if self.imagem:
            schema["image"] = self.imagem.url

        # Adiciona coordenadas se houver
        if self.latitude and self.longitude:
            schema["geo"] = {
                "@type": "GeoCoordinates",
                "latitude": self.latitude,
                "longitude": self.longitude,
            }

        # Adiciona telefone de contato se houver
        if self.telefone:
            schema["telephone"] = self.telefone

        # Monta a lista de horários (openingHoursSpecification) baseado nas celebrações SEMANAIS ativas
        horarios_schema = []
        celebracoes_semanais = self.tipos_celebracao.filter(
            ativo=True, exibir_no_site=True, recorrencia="semanal"
        )

        for cel in celebracoes_semanais:
            if cel.dia and cel.horario_inicio:
                dia_ingles = mapa_dias.get(cel.dia)
                # O formato do Schema.org exige o fechamento. Se não houver, estipulamos 1h depois ou deixamos em branco
                horario_fim = (
                    cel.horario_fim.strftime("%H:%M")
                    if cel.horario_fim
                    else cel.horario_inicio.strftime("%H:%M")
                )

                horarios_schema.append(
                    {
                        "@type": "OpeningHoursSpecification",
                        "dayOfWeek": dia_ingles,
                        "opens": cel.horario_inicio.strftime("%H:%M"),
                        "closes": horario_fim,
                    }
                )

        if horarios_schema:
            schema["openingHoursSpecification"] = horarios_schema

        # Retorna o JSON convertido em string de forma segura para o template do Django
        return mark_safe(json.dumps(schema, ensure_ascii=False))

    def save(self, *args, **kwargs):
        if not self.slug and self.nome:
            slug_base = slugify(self.nome)
            slug_unico = slug_base
            contador = 2

            while Igreja.objects.filter(slug=slug_unico).exists():
                slug_unico = f"{slug_base}-{contador}"
                contador += 1

            self.slug = slug_unico

        self.redimensionar_imagem()
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Igreja"
        verbose_name_plural = "Igrejas"
