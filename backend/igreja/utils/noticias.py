from django.utils import timezone
from django.utils.dateparse import parse_datetime


def tratar_noticia(item):
    data_original = item.get("date")
    data_formatada = None

    if data_original:
        data_parseada = parse_datetime(data_original)

        if data_parseada:
            if timezone.is_naive(data_parseada):
                data_parseada = timezone.make_aware(
                    data_parseada,
                    timezone.get_current_timezone(),
                )

            data_formatada = timezone.localtime(data_parseada)

    imagem = None
    embedded = item.get("_embedded") or {}
    midias = embedded.get("wp:featuredmedia") or []

    if isinstance(midias, list) and midias:
        imagem = midias[0].get("source_url")

    return {
        "id": item.get("id"),
        "titulo": item.get("title", {}).get("rendered", ""),
        "resumo": item.get("excerpt", {}).get("rendered", ""),
        "conteudo": item.get("content", {}).get("rendered", ""),
        "data": data_formatada,
        "link_original": item.get("link"),
        "imagem": imagem,
    }


def _melhor_imagem(img):
    srcset = img.get("srcset")

    if srcset:
        candidatos = []

        for item in srcset.split(","):
            partes = item.strip().split()
            if not partes:
                continue

            url = partes[0]
            largura = 0

            if len(partes) > 1 and partes[1].endswith("w"):
                try:
                    largura = int(partes[1].replace("w", ""))
                except ValueError:
                    largura = 0

            candidatos.append((largura, url))

        if candidatos:
            return max(candidatos, key=lambda x: x[0])[1]

    return img.get("src", "")