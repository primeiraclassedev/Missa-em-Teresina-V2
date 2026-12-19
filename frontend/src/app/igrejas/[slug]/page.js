import Link from "next/link";
import Image from "next/image";
import { notFound } from "next/navigation";
import { buscarIgreja, celebracoesDaIgreja } from "@/lib/api";
import { tipoIgreja, EstadoVazio } from "@/components/cards";
import styles from "./igreja.module.css";

export const dynamic = "force-dynamic";

export async function generateMetadata({ params }) {
  const { slug } = await params;
  try {
    const i = await buscarIgreja(slug);
    return {
      title: `${i.nome}${i.bairro ? ` — ${i.bairro}` : ""}, Teresina`,
      description: `Horários de missas e celebrações de ${i.nome}${i.bairro ? `, no bairro ${i.bairro}` : ""}, em Teresina (PI).`,
      openGraph: i.imagem_url ? { images: [i.imagem_url] } : undefined,
    };
  } catch {
    return { title: "Igreja" };
  }
}

const DIAS = ["segunda", "terca", "quarta", "quinta", "sexta", "sabado", "domingo"];

export default async function IgrejaDetalhe({ params }) {
  const { slug } = await params;
  let igreja;
  try {
    igreja = await buscarIgreja(slug);
  } catch (e) {
    if (e.status === 404) notFound();
    return (
      <section className="section"><div className="container">
        <div className="error-box" role="alert">Não conseguimos carregar esta igreja agora. Tente novamente em instantes.</div>
        <Link className="btn btn-ghost" href="/igrejas">← Todas as igrejas</Link>
      </div></section>
    );
  }

  let celebracoes = [];
  try { celebracoes = await celebracoesDaIgreja(slug); } catch { /* seção mostra vazio */ }

  const porDia = new Map();
  for (const c of celebracoes) {
    const chave = c.dia_display || "Outras datas";
    if (!porDia.has(chave)) porDia.set(chave, []);
    porDia.get(chave).push(c);
  }
  const grupos = [...porDia.entries()].sort(
    (a, b) => DIAS.indexOf(a[1][0]?.dia) - DIAS.indexOf(b[1][0]?.dia)
  );

  const mapsUrl = igreja.maps ||
    `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(`${igreja.nome}, ${igreja.endereco || ""}, Teresina PI`)}`;

  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "Church",
    name: igreja.nome,
    address: { "@type": "PostalAddress", streetAddress: igreja.endereco, addressLocality: igreja.cidade || "Teresina", addressRegion: "PI", addressCountry: "BR" },
    ...(igreja.latitude && igreja.longitude
      ? { geo: { "@type": "GeoCoordinates", latitude: igreja.latitude, longitude: igreja.longitude } } : {}),
  };

  return (
    <section className="section">
      <div className="container">
        <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
        <Link href="/igrejas">← Todas as igrejas</Link>
        <p className={`eyebrow ${styles.eyebrow}`}>{tipoIgreja(igreja)}{igreja.bairro ? ` · ${igreja.bairro}` : ""}</p>
        <h1 className={styles.h1}>{igreja.nome}</h1>
        {igreja.imagem_url && (
          <Image src={igreja.imagem_url} alt={`Foto de ${igreja.nome}`} width={1200} height={520} className={styles.foto} priority />
        )}

        <div className={styles.colunas}>
          <div>
            <h2 className={styles.h2}>Horários de celebrações</h2>
            {grupos.length ? grupos.map(([dia, lista]) => (
              <div key={dia} className={styles.dia}>
                <h3>{dia}</h3>
                <ul>
                  {lista.map((c) => (
                    <li key={c.id}>
                      <span className={styles.horario}>{c.horario_inicio || "—"}{c.horario_fim ? ` às ${c.horario_fim}` : ""}</span>
                      <span>{c.nome}{c.descricao_recorrencia ? ` · ${c.descricao_recorrencia}` : ""}
                        {c.exige_agendamento ? " · exige agendamento" : ""}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )) : (
              <EstadoVazio titulo="Sem horários cadastrados"
                texto="Ainda não há celebrações cadastradas para esta igreja. Se você conhece os horários, avise pelo e-mail de contato." />
            )}
          </div>

          <aside className={`card ${styles.info}`}>
            <h2>Informações</h2>
            {igreja.endereco && <p><strong>Endereço:</strong> {igreja.endereco}{igreja.bairro ? `, ${igreja.bairro}` : ""} — {igreja.cidade || "Teresina"}/PI</p>}
            {igreja.telefone && <p><strong>Telefone:</strong> {igreja.telefone}</p>}
            {igreja.email && <p><strong>E-mail:</strong> <a href={`mailto:${igreja.email}`}>{igreja.email}</a></p>}
            {igreja.sacerdotes && <p><strong>Sacerdotes:</strong> {igreja.sacerdotes}</p>}
            {igreja.clerigos?.length > 0 && (
              <>
                <h3>Clero</h3>
                <ul className={styles.clero}>
                  {igreja.clerigos.map((c) => (
                    <li key={c.id}><Link href={`/sacerdotes/${c.slug}`}>{c.titulo || c.nome}</Link></li>
                  ))}
                </ul>
              </>
            )}
            <div className={styles.acoes}>
              <a className="btn" href={mapsUrl} target="_blank" rel="noreferrer">Como chegar</a>
              {igreja.whatsapp_url && <a className="btn btn-ghost" href={igreja.whatsapp_url} target="_blank" rel="noreferrer">WhatsApp</a>}
              {igreja.instagram_url && <a className="btn btn-ghost" href={igreja.instagram_url} target="_blank" rel="noreferrer">Instagram</a>}
              {igreja.site && <a className="btn btn-ghost" href={igreja.site} target="_blank" rel="noreferrer">Site</a>}
            </div>
          </aside>
        </div>
      </div>
    </section>
  );
}
