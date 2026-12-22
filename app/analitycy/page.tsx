import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { analysts } from "@/lib/dane";
import { Avatar, Crumbs, Czesciowy } from "@/components/Widok";

export const metadata = { title: "Analitycy" };
export default function Page() {
  return (
    <div className="pk-page">
      <Crumbs items={[{ href: "/", label: "Ranking" }, { label: "Analitycy" }]} />
      <h1>Analitycy</h1>
      <p className="pk-lead">Wybierz analityka, aby zobaczyć jego oceny i wszystkie ocenione predykcje.</p>
      <ul className="pk-people">
        {analysts.map(a => (
          <li key={a.id}>
            <Link href={"/analitycy/" + a.id}>
              <Avatar id={a.id} size={52} />
              <span><strong>{a.name} <Czesciowy a={a} /></strong><small>{a.bio}</small></span>
              <span className="pk-stat mono">{a.metrics.predictions}<small>predykcji</small></span>
              <ChevronRight size={18} />
            </Link>
          </li>
        ))}
      </ul>
      <p className="pk-fine">Brakuje kogoś? <Link href="/wspoltworz">Dodaj kolejnego analityka</Link> – to projekt otwartoźródłowy.</p>
    </div>
  );
}
