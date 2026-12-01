from rest_framework import serializers
from .models import Igreja, TipoCelebracao


class IgrejaProximaSerializer(serializers.ModelSerializer):
    distancia_km = serializers.FloatField(read_only=True)
    link_instagram = serializers.ReadOnlyField()
    link_whatsapp = serializers.ReadOnlyField()

    class Meta:
        model = Igreja
        fields = [
            "id",
            "nome",
            "endereco",
            "bairro",
            "cidade",
            "paroquia",
            "capela",
            "aberta_ao_publico",
            "latitude",
            "longitude",
            "telefone",
            "email",
            "site",
            "facebook",
            "instagram",
            "youtube",
            "maps",
            "imagem",
            "slug",
            "link_instagram",
            "link_whatsapp",
            "distancia_km",
        ]
        
        
class IgrejaSerializer(serializers.ModelSerializer):
    link_instagram = serializers.ReadOnlyField()
    link_whatsapp = serializers.ReadOnlyField()

    class Meta:
        model = Igreja
        fields = [
            "id",
            "nome",
            "endereco",
            "bairro",
            "cidade",
            "paroquia",
            "capela",
            "aberta_ao_publico",
            "latitude",
            "longitude",
            "sacerdotes",
            "telefone",
            "imagem",
            "email",
            "site",
            "facebook",
            "instagram",
            "youtube",
            "maps",
            "slug",
            "contato_whatsapp",
            "link_instagram",
            "link_whatsapp",
        ]
        
class TipoCelebracaoSerializer(serializers.ModelSerializer):
    categoria_display = serializers.CharField(
        source="get_categoria_display",
        read_only=True
    )
    recorrencia_display = serializers.CharField(
        source="get_recorrencia_display",
        read_only=True
    )
    dia_display = serializers.CharField(
        source="get_dia_display",
        read_only=True
    )
    semana_do_mes_display = serializers.CharField(
        source="get_semana_do_mes_display",
        read_only=True
    )

    horario_inicio = serializers.TimeField(
        format="%H:%M",
        required=False,
        allow_null=True
    )
    horario_fim = serializers.TimeField(
        format="%H:%M",
        required=False,
        allow_null=True
    )

    class Meta:
        model = TipoCelebracao
        fields = [
            "id",
            "nome",
            "categoria",
            "categoria_display",
            "recorrencia",
            "recorrencia_display",
            "horario_inicio",
            "horario_fim",
            "descricao",
            "dia",
            "dia_display",
            "dia_mes",
            "data_especifica",
            "semana_do_mes",
            "semana_do_mes_display",
            "exige_agendamento",
            "exibir_no_site",
            "ativo",
        ]