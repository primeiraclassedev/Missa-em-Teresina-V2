"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { igrejasProximas } from "@/lib/api";
import { IgrejaCard } from "./cards";
import styles from "./busca.module.css";

export default function BuscaHero() {
  const router = useRouter();
  const [q, setQ] = useState("");
  const [estado, setEstado] = useState("idle"); // idle|locating|ok|erro
  const [proximas, setProximas] = useState([]);
  const [erro, setErro] = useState("");

  function buscar(e) {
    e.preventDefault();
    router.push(q.trim() ? `/igrejas?q=${encodeURIComponent(q.trim())}` : "/igrejas");
  }

  function usarLocalizacao() {
    if (!navigator.geolocation) {
      setEstado("erro");
      setErro("Seu navegador não suporta geolocalização. Busque pelo nome da igreja ou do bairro.");
      return;
    }
    setEstado("locating");
    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        try {
          const lista = await igrejasProximas(pos.coords.latitude, pos.coords.longitude);
          setProximas(lista);
          setEstado("ok");
        } catch {
          setEstado("erro");
          setErro("Não conseguimos consultar as igrejas próximas agora. Tente a busca por bairro.");
        }
      },
      () => {
        setEstado("erro");
        setErro("Permissão de localização negada. Sem problema: busque pelo nome da igreja ou do bairro.");
      },
      { timeout: 10000 }
    );
  }

  return (
    <div>
      <form onSubmit={buscar} className={styles.form} role="search">
        <div className={styles.campo}>
          <label htmlFor="busca-hero">Nome da igreja ou bairro</label>
          <input id="busca-hero" value={q} onChange={(e) => setQ(e.target.value)}
            placeholder="Ex.: São Benedito, Centro, Dirceu…" autoComplete="off" />
        </div>
        <button className="btn btn-accent" type="submit">Buscar</button>
        <button className="btn btn-ghost" type="button" onClick={usarLocalizacao} disabled={estado === "locating"}>
          {estado === "locating" ? "Localizando…" : "Usar minha localização"}
        </button>
      </form>
      <p className={styles.privacidade}>
        A localização só é pedida ao clicar no botão e é usada apenas para ordenar as igrejas pela distância.
      </p>
      {estado === "erro" && <div className="error-box" role="alert">{erro}</div>}
      {estado === "ok" && (
        proximas.length ? (
          <>
            <h2 className={styles.tituloProximas}>Igrejas mais perto de você</h2>
            <div className="grid">
              {proximas.map((i) => <IgrejaCard key={i.id} igreja={i} />)}
            </div>
          </>
        ) : <p role="status">Nenhuma igreja com localização cadastrada foi encontrada perto de você.</p>
      )}
    </div>
  );
}
