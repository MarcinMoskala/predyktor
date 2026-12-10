import Link from "next/link";
import { Komentuj } from "@/components/Komentarze";
import { notFound } from "next/navigation";
import { analyst, analysts, predictionsOf, sources, statements, outcomeInfo, type Outcome } from "@/lib/dane";
import { Avatar, Crumbs, MetricTile, metricKeys, outcomeKeys, SnapshotDate } from "@/components/Widok";
import ListaPredykcji, { type Item } from "@/components/ListaPredykcji";
import ProfilPrognoz from "@/components/ProfilPrognoz";
import { Suspense } from "react";

type Props = { params: Promise<{ id: string }> };
export const generateStaticParams = () => analysts.map(a => ({ id: a.id }));
export async function generateMetadata({ params }: Props) {
  const a = analyst((await params).id);
  return { title: a ? a.name : "Analityk" };
}

export default async function Page({ params }: Props) {
  const a = analyst((await params).id) ?? notFound();
  const preds = predictionsOf(a.id);
  const counts = Object.fromEntries(outcomeKeys.map(o => [o, preds.filter(p => p.outcome === o).length])) as Record<Outcome, number>;
  const items: Item[] = preds.map(p => ({
    id: p.id, title: p.title, outcome: p.outcome, clarity: p.clarity,
    n: p.statementIds.length, first: p.firstDate, last: p.lastDate, domain: p.domain,
    kinds: [...new Set(p.statementIds.map(s => sources[statements[s]?.sourceId]?.kind).filter(Boolean))] as ("article" | "video")[],
  }));
  return (
    <div className="pk-page">
      <Crumbs items={[{ href: "/", label: "Ranking" }, { href: "/analitycy", label: "Analitycy" }, { label: a.name }]} />
      <header className="pk-profile">
        <Avatar id={a.id} size={64} />
        <div>
          <h1>{a.name}</h1>
          <p>{a.bio}</p>
          <div className="pk-actions"><Komentuj cel={{ label: `Analityk: ${a.name}`, entity: { type: "analyst", key: a.id }, kind: "feedback" }} label="Skomentuj profil" /></div>
        </div>
        <SnapshotDate />
      </header>
      <h2 className="pk-h2">Oceny</h2>
      <div className="pk-tiles">{metricKeys.map(k => <MetricTile key={k} a={a} k={k} />)}</div>

      <ProfilPrognoz a={a} />

      <div className="pk-h-row"><h2 className="pk-h2">Rozkład wyników predykcji</h2>
        <Komentuj cel={{ label: `Rozkład wyników predykcji – ${a.name}`, entity: { type: "analyst", key: a.id }, kind: "dispute" }} ikona /></div>
      <div className="pk-dist" role="img" aria-label="Rozkład wyników">
        {outcomeKeys.filter(o => counts[o]).map(o => (
          <Link key={o} href={`?wynik=${o}#predykcje`} scroll={false} className={"tone-" + outcomeInfo[o].tone} style={{ flexGrow: counts[o] }} title={`${outcomeInfo[o].label}: ${counts[o]}`} />
        ))}
      </div>
      <ul className="pk-legend">
        {outcomeKeys.map(o => (
          <li key={o}>
            <Link href={`?wynik=${o}#predykcje`} scroll={false}>
              <i className={"tone-" + outcomeInfo[o].tone} />
              <span>{outcomeInfo[o].label}</span>
              <b className="mono">{counts[o]}</b>
            </Link>
            <small>{outcomeInfo[o].desc}</small>
          </li>
        ))}
      </ul>

      <h2 className="pk-h2">Predykcje</h2>
      <Suspense fallback={<p className="pk-count">Wczytywanie…</p>}>
        <ListaPredykcji items={items} domains={Object.fromEntries((a.metrics.profile?.domains ?? []).map(d => [d.key, d.label]))} />
      </Suspense>
    </div>
  );
}
