import { EstadoVazio } from "@/components/cards";

export const metadata = { title: "Notícias da Arquidiocese" };

// TODO(backend): não há endpoint de notícias na API (a view Django atual busca
// as matérias externamente). Quando existir GET /api/noticias/ e
// GET /api/noticias/<id>/, esta página lista os cards (foto, título, data,
// resumo) mantendo a URL /noticias/<id>. Ver README.md.
export default function Noticias() {
  return (
    <section className="section">
      <div className="container">
        <p className="eyebrow">Arquidiocese de Teresina</p>
        <h1 style={{ fontSize: "clamp(2rem,4.5vw,2.8rem)", margin: "8px 0 24px" }}>Notícias</h1>
        <EstadoVazio titulo="Notícias em preparação"
          texto="A seção de notícias da Arquidiocese está sendo preparada para a nova versão do site. Volte em breve." />
      </div>
    </section>
  );
}
