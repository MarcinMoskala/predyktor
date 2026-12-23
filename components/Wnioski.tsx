import Link from "next/link";
import { Komentuj } from "@/components/Komentarze";
import { dk, type Cel } from "@/lib/komentarz-cel";
import { outcomeInfo, predictions, type Analyst, type Insight } from "@/lib/dane";

const rodzaj: Record<Insight["kind"], string> = { "mocna-strona": "Mocna strona", "powtarzany-blad": "Powtarzany błąd", warunek: "Kiedy trafia" };
const wedlugId = new Map(predictions.map(p => [p.id, p]));
const ile = (n: number) => (n === 1 ? "prognoza" : n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 12 || n % 100 > 14) ? "prognozy" : "prognoz");

function Przyklady({ tytul, ids }: { tytul: string; ids: string[] }) {
  if (!ids.length) return null;
  return (
    <>
      <h4 className="pk-h4">{tytul}</h4>
      <ul>
        {ids.map(i => wedlugId.get(i)).filter(p => p != null).map(p => (
          <li key={p.id}><Link href={`/predykcje/${p.id}`}>{p.title}</Link> <small>{outcomeInfo[p.outcome].label.toLowerCase()}</small></li>
        ))}
      </ul>
    </>
  );
}

/** Wzorce, których nie widać w tabelach: każdy z listą prognoz za i przeciw, żeby dało się go sprawdzić. */
export default function Wnioski({ a }: { a: Analyst }) {
  if (!a.insights.length) return null;
  const cel: Cel = { label: `Wnioski – ${a.name}`, entity: { type: "profile", key: `${a.id}/wnioski`, parentKey: a.id }, path: `lib/analiza/wnioski/${a.id}.json`, kind: "dispute" };
  return (
    <section className="pk-wnioski" {...dk(cel)}>
      <div className="pk-h-row"><h2 className="pk-h2">Wnioski z tych prognoz</h2><Komentuj cel={cel} ikona /></div>
      <p className="pk-fine">Wzorce, które powtarzają się w ocenionych prognozach. Szukano ich bez wiedzy o tym, kto jest autorem, a druga kontrola sprawdziła każdy przykład.</p>
      <div className="pk-wnioski-lista">
        {a.insights.map(w => (
          <article key={w.title} className={`pk-box pk-wniosek ${w.kind}`}>
            <span className="pk-chip">{rodzaj[w.kind]}</span>
            <h3 className="pk-h3">{w.title}</h3>
            <p>{w.text}</p>
            <details>
              <summary>Potwierdza {w.support.length} {ile(w.support.length)}, przeczy {w.against.length}</summary>
              <Przyklady tytul="Potwierdzają" ids={w.support} />
              <Przyklady tytul="Przeczą" ids={w.against} />
            </details>
          </article>
        ))}
      </div>
    </section>
  );
}
