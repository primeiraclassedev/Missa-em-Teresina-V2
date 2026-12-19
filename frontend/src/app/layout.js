import Link from "next/link";
import Image from "next/image";
import "./globals.css";
import styles from "./layout.module.css";

export const metadata = {
  title: { default: "Missa em Teresina — igrejas e horários de missa", template: "%s | Missa em Teresina" },
  description: "Encontre igrejas, horários de missas, confissões e comunidades católicas em Teresina (PI). Projeto gratuito e voluntário.",
  icons: { icon: "/favicon.png" },
};

const NAV = [
  ["/", "Início"], ["/igrejas", "Igrejas"], ["/proximas-missas", "Próximas Missas"],
  ["/sacerdotes", "Sacerdotes"], ["/noticias", "Notícias"], ["/contato", "Contato"],
];

export default function RootLayout({ children }) {
  return (
    <html lang="pt-BR">
      <body>
        <header className={styles.header}>
          <div className={`container ${styles.headerInner}`}>
            <Link href="/" className={styles.logo} aria-label="Missa em Teresina — início">
              <Image src="/logo.png" alt="Missa em Teresina" width={190} height={74} priority />
            </Link>
            <nav aria-label="Navegação principal">
              <ul className={styles.nav}>
                {NAV.map(([href, label]) => (
                  <li key={href}><Link href={href}>{label}</Link></li>
                ))}
              </ul>
            </nav>
          </div>
        </header>
        <main>{children}</main>
        <footer className={styles.footer}>
          <div className={`container ${styles.footerInner}`}>
            <div>
              <p className={styles.footerTitle}>Missa em Teresina</p>
              <p>Facilitando o encontro entre o fiel e a Eucaristia em Teresina (PI). Projeto gratuito e voluntário.</p>
            </div>
            <nav aria-label="Rodapé">
              <ul className={styles.footerNav}>
                {NAV.map(([href, label]) => (
                  <li key={href}><Link href={href}>{label}</Link></li>
                ))}
              </ul>
            </nav>
            <div>
              <p><a href="mailto:contato@missaemteresina.com.br">contato@missaemteresina.com.br</a></p>
              <p><a href="https://www.instagram.com/missaemteresina" target="_blank" rel="noreferrer">Instagram @missaemteresina</a></p>
              <p>Horário desatualizado? Avise pelo e-mail informando a paróquia e o bairro.</p>
            </div>
          </div>
        </footer>
      </body>
    </html>
  );
}
