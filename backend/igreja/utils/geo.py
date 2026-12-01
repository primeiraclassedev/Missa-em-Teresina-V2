import math
import re

import requests


def extrair_coordenadas(url):
    if not url:
        return None, None

    padroes = [
        r"@(-?\d+\.\d+),(-?\d+\.\d+)",
        r"query=(-?\d+\.\d+),(-?\d+\.\d+)",
        r"q=(-?\d+\.\d+),(-?\d+\.\d+)",
    ]

    for padrao in padroes:
        match = re.search(padrao, url)
        if match:
            return match.group(1), match.group(2)

    return None, None


def expandir_e_extrair(url_curta):
    try:
        resposta = requests.get(
            url_curta,
            allow_redirects=True,
            timeout=10,
        )
        resposta.raise_for_status()
        return extrair_coordenadas(resposta.url)
    except requests.RequestException:
        return None, None


def converter_coordenada(valor, minimo, maximo):
    try:
        coordenada = float(valor)
    except (TypeError, ValueError):
        return None

    if coordenada < minimo or coordenada > maximo:
        return None

    return coordenada


def calcular_distancia(lat1, lon1, lat2, lon2):
    if None in [lat1, lon1, lat2, lon2]:
        return None

    try:
        lat1 = float(lat1)
        lon1 = float(lon1)
        lat2 = float(lat2)
        lon2 = float(lon2)
    except (TypeError, ValueError):
        return None

    raio_terra_km = 6371

    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return raio_terra_km * c


def obter_tipo_igreja(igreja):
    """
    Mantém compatibilidade com o model atual:
    paroquia=True -> Paróquia | capela=True -> Capela | padrão -> Igreja
    """
    if igreja.paroquia:
        return "Paróquia"

    if igreja.capela:
        return "Capela"

    return "Igreja"


def obter_url_maps(igreja):
    """
    Usa o link do Google Maps cadastrado ou gera um link com latitude e longitude.
    """
    if igreja.maps:
        return igreja.maps

    if igreja.latitude is not None and igreja.longitude is not None:
        return f"https://www.google.com/maps?q={igreja.latitude},{igreja.longitude}"

    return ""