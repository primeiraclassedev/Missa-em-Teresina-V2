import Link from "next/link";
import Image from "next/image";
import styles from "./cards.module.css";

export function tipoIgreja(i) {
  if (i.paroquia) return "Paróquia";
  if (i.capela) return "Capela";
  return "Igreja";
}

export function IgrejaCard({ igreja }) {
  return (
    <article className={`card ${styles.card}`}>
      {igreja.imagem_url ? (
        <Image src={igreja.imagem_url} alt={`Foto de ${igreja.nome}`} width={600} height={340} className={styles.foto} />
      ) : (
        <div className={styles.semFoto} aria-hidden="true">✝</div>
      )}
      <div className={styles.body}>
        <p className="eyebrow">{tipoIgreja(igreja)}{igreja.bairro ? ` · ${igreja.bairro}` : ""}</p>
        <h3><Link href={`/igrejas/${igreja.slug}`}>{igreja.nome}</Link></h3>
        {igreja.endereco && <p className={styles.meta}>{igreja.endereco}</p>}
        {igreja.distancia_km != null && (
          <p className={styles.distancia}>a {Number(igreja.distancia_km).toLocaleString("pt-BR")} km de você</p>
        )}
        <Link className={styles.link} href={`/igrejas/${igreja.slug}`}>Ver horários →</Link>
      </div>
    </article>
  );
}

export function CelebracaoCard({ celebracao }) {
  const c = celebracao;
  return (
    <article className={`card ${styles.card}`}>
      <div className={styles.body}>
        <p className="eyebrow">{c.categoria_display || c.categoria}</p>
        <h3>{c.nome}</h3>
        {c.igreja && (
          <p className={styles.meta}>
            <Link href={`/igrejas/${c.igreja.slug}`}>{c.igreja.nome}</Link>
            {c.igreja.bairro ? ` · ${c.igreja.bairro}` : ""}
          </p>
        )}
        <p className={styles.horario}>
          {c.proxima_data && <span>{c.proxima_data} </span>}
          {c.horario_inicio && <time>{c.horario_inicio}</time>}
          {c.horario_fim && <span> às {c.horario_fim}</span>}
        </p>
        {(c.descricao_recorrencia || c.dia_display) && (
          <p className={styles.meta}>{c.descricao_recorrencia || c.dia_display}</p>
        )}
        {c.exige_agendamento && <p className={styles.meta}>Exige agendamento</p>}
      </div>
    </article>
  );
}

export function EstadoVazio({ titulo, texto }) {
  return (
    <div className="state" role="status">
      <h2>{titulo}</h2>
      <p>{texto}</p>
    </div>
  );
}
