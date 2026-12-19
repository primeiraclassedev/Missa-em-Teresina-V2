# Missa em Teresina V2 — Front-end Next.js

Front-end novo (Next.js 16 + React 19, App Router, JavaScript) consumindo a API
Django existente em `backend/` (`/api/`). Identidade visual atual mantida:
azul-noite `#0C2036`, azul `#1E3A5F`, dourado `#D4A72C`, creme `#F4F1E8`,
Playfair Display + Inter (mesmas variáveis de `backend/static/css/base.css`),
logo e favicon copiados de `backend/static/img/logo/`.

## Como rodar

```bash
# 1. Backend Django (na pasta backend/, com o banco populado)
python manage.py runserver        # API em http://localhost:8000/api

# 2. Front-end (nesta pasta frontend/)
cp .env.example .env.local        # ajuste NEXT_PUBLIC_API_URL se preciso
npm install
npm run dev                       # http://localhost:3000
```

Produção: `npm run build && npm start`, com
`NEXT_PUBLIC_API_URL=https://<dominio-do-backend>/api`.
O build **não** exige a API no ar (páginas dinâmicas com fallback gracioso).

## Páginas

| Rota | Fonte |
|---|---|
| `/` | busca + geolocalização (`igrejas/proximas/`), `celebracoes/missas/proximas/`, `quantidades/` |
| `/igrejas?q=&bairro=&tipo=&page=` | `igrejas/` (busca/filtros no servidor, paginado) |
| `/igrejas/[slug]` | `igrejas/<slug>/` + `igrejas/<slug>/celebracoes/` agrupadas por dia, JSON-LD Church |
| `/proximas-missas?categoria=` | `celebracoes/{missas,confissoes,adoracoes,palavra,novenas}/proximas/` |
| `/sacerdotes` | preparada — falta endpoint de lista (abaixo) |
| `/sacerdotes/[slug]` | `clerigos/<slug>/` |
| `/noticias`, `/noticias/[id]` | preparadas — falta endpoint (abaixo) |
| `/contato` | formulário real `POST contatos/` |

Toda chamada passa por `src/lib/api.js` (normaliza `results`/`resultados`/lista pura).
Sem Tailwind e sem dependências novas: CSS Modules + `globals.css`, como o scaffold já usava.
O `next.config.mjs` foi simplificado (removidas flags experimentais do template) e libera
imagens remotas da API. URLs atuais preservadas (`/igrejas/<slug>`, `/noticias/<id>`).

## O que falta no backend

1. **Notícias** — hoje a view Django busca externamente; não há API.
   Sugestão: model/serializer simples ou view que reaproveite a busca atual e
   exponha `GET /api/noticias/` (lista: id, titulo, data, resumo, imagem_url) e
   `GET /api/noticias/<id>/` (idem + conteudo_html). Aí é só ligar
   `src/app/noticias/page.js` e `[id]/page.js` (TODOs marcados no código).
2. **Lista de clérigos** — só existe `GET /api/clerigos/<slug>/`.
   Sugestão curta, reaproveitando o serializer que já existe:

   ```python
   # igreja/apiSantoGuia/clerigos.py
   class ClerigoListView(ListAPIView):
       serializer_class = ClerigoResumoSerializer
       permission_classes = [AllowAny]
       queryset = Clerigo.objects.all().order_by("nome")
       filter_backends = [filters.SearchFilter]
       search_fields = ["nome"]
   # urls_api.py: path("clerigos/", ClerigoListView.as_view(), name="clerigo-list")
   ```

   Depois, `src/app/sacerdotes/page.js` lista com busca (TODO marcado).

## Decisões

- Geolocalização só após clique; distância vem do servidor (`distancia_km`).
- Números da home vêm de `quantidades/` — nada fixo no código.
- Contato valida no front (mensagem + e-mail ou telefone) e mostra o erro real da API.
- Estados carregando/erro/vazio em todas as páginas; foco visível; mobile-first; pt-BR.
