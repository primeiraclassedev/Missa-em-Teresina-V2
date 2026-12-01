from rest_framework import serializers

from .models import Clerigo, Igreja, TipoCelebracao, Contato

from .utils import (
    calcular_distancia,
    obter_tipo_igreja,
    obter_url_maps,
)


class AbsoluteURLMixin:
    def build_absolute_uri(self, url):
        request = self.context.get("request")

        if not url:
            return None

        if request:
            return request.build_absolute_uri(url)

        return url


class ClerigoResumoSerializer(AbsoluteURLMixin, serializers.ModelSerializer):
    titulo = serializers.SerializerMethodField()
    foto_url = serializers.SerializerMethodField()
    detalhe_url = serializers.SerializerMethodField()
    instagram_url = serializers.SerializerMethodField()

    class Meta:
        model = Clerigo
        fields = [
            "id",
            "nome",
            "slug",
            "titulo",
            "grau_ordem",
            "situacao",
            "foto_url",
            "instagram_url",
            "detalhe_url",
        ]

    def get_titulo(self, obj):
        return str(obj)

    def get_foto_url(self, obj):
        if obj.foto:
            return self.build_absolute_uri(obj.foto.url)

        if obj.link_foto:
            return obj.link_foto

        return None

    def get_detalhe_url(self, obj):
        try:
            return self.build_absolute_uri(obj.get_absolute_url())
        except Exception:
            return None

    def get_instagram_url(self, obj):
        return obj.instagram_url


class ClerigoSerializer(ClerigoResumoSerializer):
    idade = serializers.ReadOnlyField()
    idade_ministerio = serializers.ReadOnlyField()

    class Meta:
        model = Clerigo
        fields = [
            "id",
            "nome",
            "slug",
            "titulo",
            "grau_ordem",
            "situacao",
            "paroco",
            "monsenhor",
            "vigario_arq",
            "oficio",
            "religioso",
            "ordem",
            "sigla_ordem",
            "biografia",
            "data_nasc",
            "idade",
            "data_ordenacao_diaconal",
            "data_ordenacao_presbiteral",
            "data_ordenacao_episcopal",
            "idade_ministerio",
            "email",
            "telefone",
            "facebook",
            "instagram",
            "instagram_url",
            "youtube",
            "foto_url",
            "detalhe_url",
        ]


class IgrejaResumoSerializer(AbsoluteURLMixin, serializers.ModelSerializer):
    distancia_km = serializers.SerializerMethodField()
    imagem_url = serializers.SerializerMethodField()
    detalhe_url = serializers.SerializerMethodField()
    instagram_url = serializers.SerializerMethodField()
    whatsapp_url = serializers.SerializerMethodField()

    class Meta:
        model = Igreja
        fields = [
            "id",
            "nome",
            "slug",
            "bairro",
            "cidade",
            "endereco",
            "paroquia",
            "capela",
            "latitude",
            "longitude",
            "distancia_km",
            "imagem_url",
            "telefone",
            "instagram_url",
            "whatsapp_url",
            "detalhe_url",
        ]

    def get_imagem_url(self, obj):
        if obj.imagem:
            return self.build_absolute_uri(obj.imagem.url)
        return None

    def get_detalhe_url(self, obj):
        try:
            return self.build_absolute_uri(obj.get_absolute_url())
        except Exception:
            return None

    def get_instagram_url(self, obj):
        return obj.link_instagram

    def get_whatsapp_url(self, obj):
        return obj.link_whatsapp

    
    def get_distancia_km(self, obj):
        distancia = getattr(obj, "distancia_km", None)

        if distancia is None:
            return None

        return round(distancia, 2)


class IgrejaSerializer(IgrejaResumoSerializer):
    clerigos = ClerigoResumoSerializer(many=True, read_only=True)
    distancia_km = serializers.SerializerMethodField()

    class Meta:
        model = Igreja
        fields = [
            "id",
            "nome",
            "slug",
            "bairro",
            "cidade",
            "endereco",
            "paroquia",
            "capela",
            "aberta_ao_publico",
            "latitude",
            "longitude",
            "sacerdotes",
            "clerigos",
            "telefone",
            "email",
            "site",
            "facebook",
            "instagram",
            "instagram_url",
            "youtube",
            "maps",
            "contato_whatsapp",
            "whatsapp_url",
            "imagem_url",
            "distancia_km",
            "detalhe_url",
        ]

    def get_distancia_km(self, obj):
        distancia = getattr(obj, "distancia_km", None)

        if distancia is None:
            return None

        return round(distancia, 2)


class IgrejaMapaSerializer(IgrejaResumoSerializer):
    tipo = serializers.SerializerMethodField()

    class Meta:
        model = Igreja
        fields = [
            "id",
            "nome",
            "slug",
            "tipo",
            "bairro",
            "cidade",
            "endereco",
            "latitude",
            "longitude",
            "telefone",
            "imagem_url",
            "detalhe_url",
        ]

    def get_tipo(self, obj):
        if obj.paroquia:
            return "Paróquia"

        if obj.capela:
            return "Capela"

        return "Igreja"


class TipoCelebracaoSerializer(serializers.ModelSerializer):
    igreja = IgrejaResumoSerializer(read_only=True)

    categoria_display = serializers.SerializerMethodField()
    recorrencia_display = serializers.SerializerMethodField()
    dia_display = serializers.SerializerMethodField()
    descricao_recorrencia = serializers.SerializerMethodField()

    proxima_data = serializers.SerializerMethodField()
    proxima_data_iso = serializers.SerializerMethodField()

    horario_inicio = serializers.TimeField(
        format="%H:%M",
        allow_null=True,
    )
    horario_fim = serializers.TimeField(
        format="%H:%M",
        allow_null=True,
    )
    data_especifica = serializers.DateField(
        format="%d/%m/%Y",
        allow_null=True,
    )

    class Meta:
        model = TipoCelebracao
        fields = [
            "id",
            "igreja",
            "nome",
            "categoria",
            "categoria_display",
            "recorrencia",
            "recorrencia_display",
            "descricao_recorrencia",
            "dia",
            "dia_display",
            "dia_mes",
            "semana_do_mes",
            "data_especifica",
            "proxima_data",
            "proxima_data_iso",
            "horario_inicio",
            "horario_fim",
            "descricao",
            "exige_agendamento",
            "ativo",
            "exibir_no_site",
        ]

    def get_categoria_display(self, obj):
        return obj.get_categoria_display()

    def get_recorrencia_display(self, obj):
        return obj.get_recorrencia_display()

    def get_dia_display(self, obj):
        if obj.dia:
            return obj.get_dia_display()

        return None

    def get_descricao_recorrencia(self, obj):
        # Utiliza a propriedade que já existe no model.
        return obj.descricao_recorrencia

    def get_proxima_data(self, obj):
        proxima_data = getattr(obj, "proxima_data", None)

        if not proxima_data:
            return None

        return proxima_data.strftime("%d/%m/%Y")

    def get_proxima_data_iso(self, obj):
        proxima_data = getattr(obj, "proxima_data", None)

        if not proxima_data:
            return None

        return proxima_data.isoformat()



class IgrejaProximaSerializer(IgrejaResumoSerializer):
    distancia_km = serializers.SerializerMethodField()

    class Meta:
        model = Igreja
        fields = [
            "id",
            "nome",
            "slug",
            "bairro",
            "cidade",
            "endereco",
            "paroquia",
            "capela",
            "latitude",
            "longitude",
            "imagem_url",
            "telefone",
            "instagram_url",
            "whatsapp_url",
            "distancia_km",
            "detalhe_url",
        ]

    def get_distancia_km(self, obj):
        distancia = getattr(obj, "distancia_km", None)

        if distancia is None:
            return None

        return round(float(distancia), 2)


class ContatoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contato
        fields = [
            "uuid",
            "nome",
            "email",
            "telefone",
            "mensagem",
            "data",
        ]
        read_only_fields = ["uuid", "data"]

    def validate(self, attrs):
        email = attrs.get("email")
        telefone = attrs.get("telefone")
        mensagem = attrs.get("mensagem")

        if not email and not telefone:
            raise serializers.ValidationError(
                {
                    "contato": (
                        "Informe pelo menos um meio de contato: "
                        "e-mail ou telefone."
                    )
                }
            )

        if not mensagem or not mensagem.strip():
            raise serializers.ValidationError(
                {"mensagem": "A mensagem não pode ficar vazia."}
            )

        return attrs

    def validate_nome(self, value):
        if value:
            return value.strip()

        return value

    def validate_telefone(self, value):
        if value:
            return value.strip()

        return value


class LocalizacaoMapaSerializer(serializers.Serializer):
    """
    Valida os parâmetros recebidos pela URL:

    /api/igrejas/mapa/?lat=-5.0892&lon=-42.8016
    """

    lat = serializers.FloatField(
        required=False,
        min_value=-90,
        max_value=90,
    )

    lon = serializers.FloatField(
        required=False,
        min_value=-180,
        max_value=180,
    )

    def validate(self, attrs):
        latitude = attrs.get("lat")
        longitude = attrs.get("lon")

        if latitude is None and longitude is None:
            return attrs

        if latitude is None or longitude is None:
            raise serializers.ValidationError(
                {
                    "localizacao": (
                        "Informe latitude e longitude juntas."
                    )
                }
            )

        return attrs



class MapaIgrejasSerializer(serializers.ModelSerializer):
    tipo = serializers.SerializerMethodField()
    bairro = serializers.SerializerMethodField()
    telefone = serializers.SerializerMethodField()
    distancia_km = serializers.SerializerMethodField()
    url = serializers.SerializerMethodField()
    maps = serializers.SerializerMethodField()

    class Meta:
        model = Igreja
        fields = [
            "id",
            "nome",
            "tipo",
            "endereco",
            "bairro",
            "cidade",
            "telefone",
            "latitude",
            "longitude",
            "distancia_km",
            "url",
            "maps",
        ]

    def get_tipo(self, igreja):
        return obter_tipo_igreja(igreja)

    def get_bairro(self, igreja):
        return igreja.bairro or ""

    def get_telefone(self, igreja):
        return igreja.telefone or ""

    def get_distancia_km(self, igreja):
        latitude_usuario = self.context.get("latitude_usuario")
        longitude_usuario = self.context.get("longitude_usuario")

        if latitude_usuario is None or longitude_usuario is None:
            return None

        distancia = calcular_distancia(
            latitude_usuario,
            longitude_usuario,
            igreja.latitude,
            igreja.longitude,
        )

        if distancia is None:
            return None

        return round(distancia, 2)

    def get_url(self, igreja):
        request = self.context.get("request")
        url = igreja.get_absolute_url()

        if request:
            return request.build_absolute_uri(url)

        return url

    def get_maps(self, igreja):
        return obter_url_maps(igreja)



class SantoDoDiaSerializer(serializers.Serializer):
    titulo = serializers.CharField()
    nome = serializers.CharField()
    data = serializers.CharField()
    imagem_url = serializers.URLField(
        allow_null=True,
        required=False
    )
    imagem_alt = serializers.CharField()
    conteudo_html = serializers.CharField()
    fonte_url = serializers.URLField()


class QuantidadesClassesSerializer(serializers.Serializer):
    igrejas = serializers.IntegerField()
    celebracoes = serializers.IntegerField()
    sacerdotes = serializers.IntegerField()