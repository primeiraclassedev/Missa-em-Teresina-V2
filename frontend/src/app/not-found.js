import Link from "next/link";

export default function NaoEncontrado() {
  return (
    <section className="section">
      <div className="container state">
        <h1>Página não encontrada</h1>
        <p>O endereço que você acessou não existe ou foi movido.</p>
        <p style={{ marginTop: 20 }}><Link className="btn" href="/">Voltar ao início</Link></p>
      </div>
    </section>
  );
}
