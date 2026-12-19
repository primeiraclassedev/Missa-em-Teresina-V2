import Link from "next/link";
import { CelebracaoCard, EstadoVazio } from "@/components/cards";
import { proximasCelebracoes } from "@/lib/api";
import styles from "../igrejas/igrejas.module.css";

export const dynamic = "force-dynamic";
export const metadata = { title: "Próximas missas em Teresina" };

const CATEGORIAS = [
  ["missas", "Missas"], ["confissoes", "Confissões"], ["adoracoes", "Adorações"],
  ["palavra", "Celebrações da Palavra"], ["novenas", "Novenas"],
];

export default async function ProximasMissas({ searchParams }) {
  const sp = await searchParams;
  const categoria = CATEGORIAS.some(([c]) => c === sp?.categoria) ? sp.categoria : "missas";
  const pagina = Math.max(1, parseInt(sp?.pagina || "1", 10) || 1);

  let resultado = null;
  let erro = false;
  try { resultado = await proximasCelebracoes(categoria, pagina); } catch { erro = true; }

  return (
    <section className="section">
      <div className="container">
        <p className="eyebrow">Agenda</p>
        <h1 className={styles.h1}>Próximas celebrações</h1>
        <nav aria-label="Categoria" style={{ display: "flex", gap: 10, flexWrap: "wrap", marginBottom: 28 }}>
          {CATEGORIAS.map(([c, label]) => (
            <Link key={c} href={`/proximas-missas?categoria=${c}`}
              className={c === categoria ? "btn" : "btn btn-ghost"} aria-current={c === categoria ? "page" : undefined}>
              {label}
            </Link>
          ))}
        </nav>

        {erro && <div className="error-box" role="alert">Não conseguimos carregar as celebrações agora. Tente novamente em instantes.</div>}
        {resultado && (resultado.itens.length ? (
          <>
            <div className="grid">
              {resultado.itens.map((c) => <CelebracaoCard key={c.id} celebracao={c} />)}
            </div>
            <nav className={styles.paginacao} aria-label="Paginação">
              {pagina > 1 && <Link className="btn btn-ghost" href={`/proximas-missas?categoria=${categoria}&pagina=${pagina - 1}`}>← Anterior</Link>}
              <span>Página {pagina}</span>
              {resultado.itens.length >= 10 && <Link className="btn btn-ghost" href={`/proximas-missas?categoria=${categoria}&pagina=${pagina + 1}`}>Próxima →</Link>}
            </nav>
          </>
        ) : (
          <EstadoVazio titulo="Nada por aqui ainda"
            texto="Não há celebrações desta categoria cadastradas para os próximos dias." />
        ))}
      </div>
    </section>
  );
}
