import Link from "next/link";
import Image from "next/image";
import { notFound } from "next/navigation";
import { buscarClerigo } from "@/lib/api";
import styles from "./sacerdote.module.css";

export const dynamic = "force-dynamic";

export async function generateMetadata({ params }) {
  const { slug } = await params;
  try {
    const c = await buscarClerigo(slug);
    return { title: c.titulo || c.nome, description: `Conheça ${c.titulo || c.nome}, sacerdote em Teresina (PI).` };
  } catch { return { title: "Sacerdote" }; }
}

const fmtData = (d) => (d ? new Date(`${d}T12:00:00`).toLocaleDateString("pt-BR") : null);

export default async function SacerdoteDetalhe({ params }) {
  const { slug } = await params;
  let c;
  try {
    c = await buscarClerigo(slug);
  } catch (e) {
    if (e.status === 404) notFound();
    return (
      <section className="section"><div className="container">
        <div className="error-box" role="alert">Não conseguimos carregar este perfil agora. Tente novamente em instantes.</div>
        <Link className="btn btn-ghost" href="/sacerdotes">← Sacerdotes</Link>
      </div></section>
    );
  }

  const fatos = [
    ["Grau de ordem", c.grau_ordem],
    ["Ofício", c.oficio],
    ["Ordem religiosa", c.ordem && `${c.ordem}${c.sigla_ordem ? ` (${c.sigla_ordem})` : ""}`],
    ["Nascimento", fmtData(c.data_nasc)],
    ["Ordenação diaconal", fmtData(c.data_ordenacao_diaconal)],
    ["Ordenação presbiteral", fmtData(c.data_ordenacao_presbiteral)],
    ["Ordenação episcopal", fmtData(c.data_ordenacao_episcopal)],
    ["Anos de ministério", c.idade_ministerio],
  ].filter(([, v]) => v);

  return (
    <section className="section">
      <div className="container">
        <Link href="/sacerdotes">← Sacerdotes</Link>
        <div className={styles.topo}>
          {c.foto_url
            ? <Image src={c.foto_url} alt={`Foto de ${c.nome}`} width={260} height={320} className={styles.foto} priority />
            : <div className={styles.semFoto} aria-hidden="true">✝</div>}
          <div>
            <p className="eyebrow">{c.paroco ? "Pároco" : c.monsenhor ? "Monsenhor" : "Sacerdote"}</p>
            <h1 className={styles.h1}>{c.titulo || c.nome}</h1>
            {c.biografia && <p className={styles.bio}>{c.biografia}</p>}
            <div className={styles.acoes}>
              {c.instagram_url && <a className="btn btn-ghost" href={c.instagram_url} target="_blank" rel="noreferrer">Instagram</a>}
              {c.facebook && <a className="btn btn-ghost" href={c.facebook} target="_blank" rel="noreferrer">Facebook</a>}
              {c.youtube && <a className="btn btn-ghost" href={c.youtube} target="_blank" rel="noreferrer">YouTube</a>}
              {c.email && <a className="btn btn-ghost" href={`mailto:${c.email}`}>E-mail</a>}
            </div>
          </div>
        </div>
        {fatos.length > 0 && (
          <dl className={styles.fatos}>
            {fatos.map(([k, v]) => (
              <div key={k}><dt>{k}</dt><dd>{v}</dd></div>
            ))}
          </dl>
        )}
      </div>
    </section>
  );
}
