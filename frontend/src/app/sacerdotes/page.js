import Link from "next/link";
import { EstadoVazio } from "@/components/cards";

export const metadata = { title: "Sacerdotes" };

// TODO(backend): a API ainda não tem lista de clérigos (só GET /api/clerigos/<slug>/).
// Quando existir GET /api/clerigos/ (ListAPIView com ClerigoResumoSerializer),
// esta página lista os sacerdotes com busca. Ver README.md.
export default function Sacerdotes() {
  return (
    <section className="section">
      <div className="container">
        <p className="eyebrow">Clero</p>
        <h1 style={{ fontSize: "clamp(2rem,4.5vw,2.8rem)", margin: "8px 0 24px" }}>Sacerdotes</h1>
        <EstadoVazio titulo="Lista em preparação"
          texto="A lista de sacerdotes está sendo preparada. Por enquanto, você encontra o clero de cada paróquia na página da igreja." />
        <p style={{ textAlign: "center" }}>
          <Link className="btn btn-ghost" href="/igrejas">Ver igrejas e paróquias</Link>
        </p>
      </div>
    </section>
  );
}
