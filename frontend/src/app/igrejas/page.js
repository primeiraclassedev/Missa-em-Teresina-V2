import Link from "next/link";
import { IgrejaCard, EstadoVazio } from "@/components/cards";
import { listarIgrejas } from "@/lib/api";
import styles from "./igrejas.module.css";

export const dynamic = "force-dynamic";
export const metadata = { title: "Igrejas em Teresina" };

export default async function Igrejas({ searchParams }) {
  const sp = await searchParams;
  const q = sp?.q || "";
  const bairro = sp?.bairro || "";
  const tipo = sp?.tipo || "";
  const page = Math.max(1, parseInt(sp?.page || "1", 10) || 1);

  let resultado = null;
  let erro = false;
  try {
    resultado = await listarIgrejas({ search: q, bairro, tipo, page });
  } catch { erro = true; }

  const qs = (p) => {
    const params = new URLSearchParams();
    if (q) params.set("q", q);
    if (bairro) params.set("bairro", bairro);
    if (tipo) params.set("tipo", tipo);
    params.set("page", String(p));
    return `/igrejas?${params}`;
  };

  return (
    <section className="section">
      <div className="container">
        <p className="eyebrow">Diretório</p>
        <h1 className={styles.h1}>Igrejas em Teresina</h1>

        <form className={styles.filtros} action="/igrejas" method="get" role="search">
          <div>
            <label htmlFor="q">Buscar por nome ou bairro</label>
            <input id="q" name="q" defaultValue={q} placeholder="Ex.: Nossa Senhora do Amparo" />
          </div>
          <div>
            <label htmlFor="bairro">Bairro</label>
            <input id="bairro" name="bairro" defaultValue={bairro} placeholder="Ex.: Centro" />
          </div>
          <div>
            <label htmlFor="tipo">Tipo</label>
            <select id="tipo" name="tipo" defaultValue={tipo}>
              <option value="">Todas</option>
              <option value="paroquia">Paróquias</option>
              <option value="capela">Capelas</option>
            </select>
          </div>
          <button className="btn" type="submit">Filtrar</button>
          {(q || bairro || tipo) && <Link className="btn btn-ghost" href="/igrejas">Limpar</Link>}
        </form>

        {erro && (
          <div className="error-box" role="alert">
            Não conseguimos carregar as igrejas agora. Confira se a API está no ar e tente novamente.
          </div>
        )}

        {resultado && (
          resultado.itens.length ? (
            <>
              <p className={styles.total} role="status">
                {resultado.total} {resultado.total === 1 ? "igreja encontrada" : "igrejas encontradas"}
              </p>
              <div className="grid">
                {resultado.itens.map((i) => <IgrejaCard key={i.id} igreja={i} />)}
              </div>
              <nav className={styles.paginacao} aria-label="Paginação">
                {page > 1 && <Link className="btn btn-ghost" href={qs(page - 1)}>← Anterior</Link>}
                <span>Página {page}</span>
                {resultado.next && <Link className="btn btn-ghost" href={qs(page + 1)}>Próxima →</Link>}
              </nav>
            </>
          ) : (
            <EstadoVazio titulo="Nenhuma igreja encontrada"
              texto="Tente outro nome ou bairro — ou limpe os filtros para ver todas as igrejas cadastradas." />
          )
        )}
      </div>
    </section>
  );
}
