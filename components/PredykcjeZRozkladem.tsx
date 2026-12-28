import Link from "next/link";
import { Suspense } from "react";
import { Komentuj } from "@/components/Komentarze";
import ListaPredykcji, { type Item } from "@/components/ListaPredykcji";
import { outcomeKeys } from "@/components/Widok";
import { outcomeInfo, sources, statements, type Outcome, type Subject } from "@/lib/dane";

/** Rozkład wyników i filtrowana lista predykcji – wspólne dla analityka, książki i źródła. */
export default function PredykcjeZRozkladem({ a }: { a: Subject }) {
  const book = a.type === "book";
  const counts = Object.fromEntries(outcomeKeys.map(o => [o, a.predictions.filter(p => p.outcome === o).length])) as Record<Outcome, number>;
  const items: Item[] = a.predictions.map(p => ({
    id: p.id, title: p.title, outcome: p.outcome, kind: p.kind,
    n: p.statementIds.length, first: p.firstDate, last: p.lastDate, domain: p.domain, rank: p.rank,
    chapter: book ? statements[p.statementIds[0]]?.chapter?.replace(/^Rozdział (\S+).*$/, "rozdz. $1") : undefined,
    kinds: [...new Set(p.statementIds.map(s => sources[statements[s]?.sourceId]?.kind).filter(Boolean))],
  }));
  return (
    <>
      <div className="pk-h-row"><h2 className="pk-h2">Rozkład wyników predykcji</h2>
        <Komentuj cel={{ label: `Rozkład wyników predykcji – ${a.name}`, entity: { type: a.type, key: a.id }, kind: "dispute" }} ikona /></div>
      <div className="pk-dist" role="img" aria-label="Rozkład wyników">
        {outcomeKeys.filter(o => counts[o]).map(o => (
          <Link key={o} href={`?wynik=${o}&rodzaj=wszystkie#predykcje`} scroll={false} className={"tone-" + outcomeInfo[o].tone} style={{ flexGrow: counts[o] }} title={`${outcomeInfo[o].label}: ${counts[o]}`} />
        ))}
      </div>
      <ul className="pk-legend">
        {outcomeKeys.map(o => (
          <li key={o}>
            <Link href={`?wynik=${o}&rodzaj=wszystkie#predykcje`} scroll={false}>
              <i className={"tone-" + outcomeInfo[o].tone} />
              <span>{outcomeInfo[o].label}</span>
              <b className="mono">{counts[o]}</b>
            </Link>
            <small>{outcomeInfo[o].desc}</small>
          </li>
        ))}
      </ul>

      <h2 className="pk-h2">Predykcje</h2>
      <p className="pk-fine">Ocenione prognozy: {a.metrics.kinds.ocenione} · otwarte: {a.metrics.kinds.otwarte} · warunkowe: {a.metrics.kinds.warunkowe} · możliwości i opisy: {a.metrics.kinds.mozliwosci}.</p>
      <Suspense fallback={<p className="pk-count">Wczytywanie…</p>}>
        <ListaPredykcji items={items} domains={Object.fromEntries((a.metrics.profile?.domains ?? []).map(d => [d.key, d.label]))} />
      </Suspense>
    </>
  );
}
