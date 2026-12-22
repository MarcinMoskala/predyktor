import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { analysts, books, metricInfo, outcomeInfo } from "@/lib/dane";
import { Badge, Crumbs, metricKeys, outcomeKeys } from "@/components/Widok";
import { Explain } from "@/components/Wzory";
import { Komentuj } from "@/components/Komentarze";
import { dk } from "@/lib/komentarz-cel";

export const metadata = { title: "Jak oceniamy" };
export default function Page() {
  const first = analysts[0]?.id;
  return (
    <div className="pk-page">
      <Crumbs items={[{ href: "/", label: "Ranking" }, { label: "Jak oceniamy" }]} />
      <h1>Jak oceniamy</h1>
      <p className="pk-lead">
        Każdy analityk dostaje trzy oceny. Każda odpowiada na jedno pytanie i jest liczona prostym wzorem. Najważniejsza zasada: <b>tezę oceniamy na tle tego, co było wiadomo w dniu, w którym padła</b> – trafienie oczywistości jest warte mało, trafienie tezy, w którą mało kto wierzył, bardzo dużo. Poniżej skrót; pełny opis z liczbami konkretnego analityka znajdziesz na stronie jego oceny.
      </p>
      {metricKeys.map(k => (
        <section key={k} id={k} className="pk-section" {...dk({ label: `Jak oceniamy: ${metricInfo[k].label}`, entity: { type: "method", key: k }, path: "components/Wzory.tsx", kind: "question" })}>
          <div className="pk-h-row"><h2 className="pk-h2">{metricInfo[k].label}</h2>
            <Komentuj cel={{ label: `Jak oceniamy: ${metricInfo[k].label}`, entity: { type: "method", key: k }, path: "components/Wzory.tsx", kind: "question" }} ikona /></div>
          <p className="pk-question">{metricInfo[k].question}</p>
          <Explain k={k} />
          {first && (
            <p className="pk-linkrow">
              Zobacz na przykładzie: {analysts.map(a => <Link key={a.id} href={`/analitycy/${a.id}/${k}`}>{a.name}</Link>)}
            </p>
          )}
        </section>
      ))}
      <section id="wyniki" className="pk-section" {...dk({ label: "Kategorie wyniku predykcji", entity: { type: "method", key: "wyniki" }, kind: "question" })}>
        <div className="pk-h-row"><h2 className="pk-h2">Sześć kategorii wyniku predykcji</h2>
          <Komentuj cel={{ label: "Kategorie wyniku predykcji", entity: { type: "method", key: "wyniki" }, kind: "question" }} ikona /></div>
        <ul className="pk-outcomes">
          {outcomeKeys.map(o => (
            <li key={o}>
              <Badge outcome={o} />
              <span>{outcomeInfo[o].desc}</span>
              <small>{["sprawdzona", "chybiona"].includes(o) ? "Wchodzi do trafności z wagą 1." : o.startsWith("kierunek") ? "Wchodzi do trafności z wagą ½." : o === "otwarta" ? "Nie wchodzi do trafności." : "Nie wchodzi do trafności, nie daje punktów śmiałości, obniża jasność."}</small>
            </li>
          ))}
        </ul>
        <Link className="pk-link" href="/metodologia">Szczegółowa metodologia v1 <ChevronRight size={14} /></Link>
      </section>
      {books.length > 0 && <section id="ksiazki" className="pk-section" {...dk({ label: "Jak oceniamy książki", entity: { type: "method", key: "ksiazki" }, kind: "question" })}>
        <div className="pk-h-row"><h2 className="pk-h2">Jak oceniamy książki</h2>
          <Komentuj cel={{ label: "Jak oceniamy książki", entity: { type: "method", key: "ksiazki" }, kind: "question" }} ikona /></div>
        <p>Książkę czytamy całą, akapit po akapicie, i zapisujemy każdą prognozę razem z pełnymi akapitami, w których padła. Osobna kontrola sprawdza, czy z tych akapitów naprawdę wynika, że autor to zapowiedział; rozważania typu „gdyby…”, opisy stanu obecnego i oczywistości odpadają. Potem predykcje przechodzą tę samą ślepą ocenę co wszystkie inne: oceniający nie zna autora ani tytułu.</p>
        <p>Książka ma własne oceny i <Link className="pk-inline" href="/ksiazki">własną stronę</Link>, a jej predykcje wchodzą też do oceny autora. Jeśli autor postawił tę samą tezę również w artykule lub filmie, w jego ocenie liczy się ona raz, z datą pierwszej wypowiedzi.</p>
      </section>}
    </div>
  );
}
