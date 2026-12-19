import ContatoForm from "./ContatoForm";

export const metadata = { title: "Contato" };

export default function Contato() {
  return (
    <section className="section">
      <div className="container" style={{ maxWidth: 720 }}>
        <p className="eyebrow">Fale conosco</p>
        <h1 style={{ fontSize: "clamp(2rem,4.5vw,2.8rem)", margin: "8px 0 16px" }}>Contato</h1>
        <p style={{ marginBottom: 28, color: "var(--text-secondary)" }}>
          Achou um horário desatualizado ou quer cadastrar uma igreja? Conte pra gente —
          informe o nome da paróquia e o bairro. Você também pode escrever para{" "}
          <a href="mailto:contato@missaemteresina.com.br">contato@missaemteresina.com.br</a> ou
          chamar no Instagram{" "}
          <a href="https://www.instagram.com/missaemteresina" target="_blank" rel="noreferrer">@missaemteresina</a>.
        </p>
        <ContatoForm />
      </div>
    </section>
  );
}
