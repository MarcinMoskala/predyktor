import Link from "next/link";
import { notFound } from "next/navigation";
import { ExternalLink } from "lucide-react";
import { analyst, dateLabel, explainLabel, outlet, predictions, predictionUrl, pts, sources, statements } from "@/lib/dane";
import { Avatar, Badge, Crumbs, fmt, KindIcon } from "@/components/Widok";
import { TezyMaterialu } from "@/components/Wyjasnienia";
import { Komentuj } from "@/components/Komentarze";
import { dk } from "@/lib/komentarz-cel";
import { decodeId } from "@/lib/tekst";

type Props = { params: Promise<{ id: string }> };
// Materiałów są tysiące: renderujemy na żądanie i cache'ujemy, jak wypowiedzi.
export const generateStaticParams = () => [];
export const dynamicParams = true;
export async function generateMetadata({ params }: Props) {
  const s = sources[decodeId((await params).id)];
  return { title: s ? s.title : "Materiał" };
}

/** Jeden artykuł albo nagranie: jakość wyjaśnień i prognozy, które w nim padły. */
export default async function Page({ params }: Props) {
  const s = sources[decodeId((await params).id)];
  if (!s?.explain || s.bookId) notFound();
  const a = analyst(s.person)!, e = s.explain, z = s.outlet ? outlet(s.outlet) : undefined;
  const prognozy = predictions.filter(p => p.statementIds.some(i => statements[i]?.sourceId === s.id));
  const cel = { label: `Jakość wyjaśnień: „${s.title}”`, entity: { type: "metric", key: `${s.id}/wyjasnienia`, parentKey: a.id }, path: `lib/analiza/wyjasnienia/${a.id}.json`, kind: "dispute" as const };
  return (
    <div className="pk-page">
      <Crumbs items={[{ href: "/", label: "Ranking" }, { href: "/analitycy/" + a.id, label: a.name }, { href: `/analitycy/${a.id}/wyjasnienia`, label: "Wyjaśnienia" }, { label: "Materiał" }]} />
      <header className="pk-profile">
        <Avatar id={a.id} size={52} />
        <div>
          <h1>{s.title}</h1>
          <p><KindIcon kind={s.kind} /> · <Link className="pk-inline" href={"/analitycy/" + a.id}>{a.name}</Link> · {z ? <Link className="pk-inline" href={"/zrodla/" + z.id}>{z.name}</Link> : s.publisher ?? "nieznany wydawca"} · {dateLabel(s.date)}</p>
          <div className="pk-actions">
            <a className="pk-btn" href={s.url} target="_blank" rel="noreferrer">Otwórz oryginał <ExternalLink size={13} /></a>
            <Komentuj cel={cel} />
          </div>
        </div>
      </header>
      <section className="pk-section" {...dk(cel)}>
        <div className="pk-facts">
          <div><small>Jakość wyjaśnień</small><strong className="mono">{pts(e.score)}<i>/ 100</i></strong><p>To ocena subiektywna: wyjaśnienia {explainLabel(e.score)}. Sprawdzamy, ile można się nauczyć z uzasadnienia głównych tez, a nie to, czy się sprawdziły. <Link className="pk-inline" href="/metodologia#wyjasnienia">Jak oceniamy</Link></p></div>
          <div><small>Słowa autora</small><strong className="mono">{fmt(e.words)}</strong><p>Tyle waży ten materiał w średniej autora{z ? " i źródła" : ""}.{e.runs > 1 ? " Oceniono go dwa razy, niezależnie, a wynik to średnia. Poniżej jest jedna z tych ocen." : ""}</p></div>
        </div>
        <h2 className="pk-h2">Główne tezy i ich wyjaśnienie</h2>
        <TezyMaterialu e={e} />
        <p className="pk-fine">Streszczenia i punkty przygotował model językowy. Oceniający nie znał autora ani tytułu. Jeśli coś się nie zgadza, zgłoś to przyciskiem powyżej.</p>
      </section>
      {prognozy.length > 0 && (
        <section className="pk-section">
          <h2 className="pk-h2">Prognozy z tego materiału</h2>
          <table className="pk-table">
            <tbody>{prognozy.map(p => <tr key={p.id}><td><Link href={predictionUrl(p.id)}>{p.thesis ?? p.title}</Link></td><td className="r"><Badge outcome={p.outcome} /></td></tr>)}</tbody>
          </table>
        </section>
      )}
    </div>
  );
}
