from rest_framework.pagination import PageNumberPagination


class CelebracoesPagination(PageNumberPagination):
    """
    Paginação fixa de 10 celebrações por página.

    Exemplos:
    ?pagina=1
    ?pagina=2
    ?pagina=ultima
    """

    page_size = 10
    page_query_param = "pagina"
    last_page_strings = ("ultima",)