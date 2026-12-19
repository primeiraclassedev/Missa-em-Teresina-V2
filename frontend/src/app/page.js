import Link from "next/link";
import BuscaHero from "@/components/BuscaHero";
import { CelebracaoCard, EstadoVazio } from "@/components/cards";
import { proximasCelebracoes, quantidades } from "@/lib/api";
import styles from "./home.module.css";

export const dynamic = "force-dynamic";

async function seguro(fn, fallback) {
  try { return await fn(); } catch { return fallback; }
}

export default async function Home() {
  const [missas, numeros] = await Promise.all([
    seguro(() => proximasCelebracoes("missas", 1), { itens: [], total: 0 }),
    seguro(() => quantidades(), null),
  ]);

  return (
    <>
      <section className={styles.hero}>
        <div className="container">
          <p className="eyebrow">Teresina · Piauí</p>
          <h1>Encontre a missa mais próxima de você</h1>
          <p className={styles.sub}>
            Igrejas, horários de celebrações e comunidades católicas de Teresina,
            reunidos num só lugar — gratuito e feito por voluntários.
          </p>
          <BuscaHero />
        </div>
      </section>

      <section className="section">
        <div className="container">
          <p className="eyebrow">Celebrações</p>
          <h2 className={styles.h2}>Próximas missas</h2>
          {missas.itens.length ? (
            <>
              <div className="grid">
                {missas.itens.slice(0, 6).map((c) => <CelebracaoCard key={c.id} celebracao={c} />)}
              </div>
              <p className={styles.verTodas}><Link className="btn btn-ghost" href="/proximas-missas">Ver todas as próximas missas</Link></p>
            </>
          ) : (
            <EstadoVazio titulo="Horários indisponíveis no momento"
              texto="Não conseguimos carregar as próximas missas agora. Tente novamente em instantes ou busque uma igreja pelo nome." />
          )}
        </div>
      </section>

      <section className={styles.missao}>
        <div className="container">
          <p className="eyebrow">Nossa missão</p>
          <h2 className={styles.h2}>Tecnologia como ponte para o sagrado</h2>
          <p className={styles.missaoTexto}>
            O Missa em Teresina nasceu para facilitar o encontro entre o fiel e a Eucaristia:
            saber onde e a que horas há missa, confissão e adoração, sem precisar caçar
            informação em dezenas de perfis.
          </p>
          <blockquote className={styles.citacao}>
            “Onde dois ou três estiverem reunidos em meu nome, eu estou ali, no meio deles.”
          </blockquote>
          {numeros && (
            <dl className={styles.numeros}>
              <div><dt>Igrejas cadastradas</dt><dd>{numeros.igrejas}</dd></div>
              <div><dt>Celebrações cadastradas</dt><dd>{numeros.celebracoes}</dd></div>
              <div><dt>Sacerdotes</dt><dd>{numeros.sacerdotes}</dd></div>
              <div><dt>Custo para o fiel</dt><dd>100% gratuito</dd></div>
            </dl>
          )}
        </div>
      </section>
    </>
  );
}
