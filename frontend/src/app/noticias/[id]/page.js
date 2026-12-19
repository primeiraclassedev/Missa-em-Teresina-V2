import Link from "next/link";
import { EstadoVazio } from "@/components/cards";

export const metadata = { title: "Notícia" };

// TODO(backend): depende de GET /api/noticias/<id>/ (ver ../page.js e README.md).
// A rota /noticias/<id> já fica reservada para não quebrar links existentes.
export default function NoticiaDetalhe() {
  return (
    <section className="section">
      <div className="container">
        <Link href="/noticias">← Notícias</Link>
        <EstadoVazio titulo="Matéria em preparação"
          texto="Esta notícia ainda não está disponível na nova versão do site." />
      </div>
    </section>
  );
}
