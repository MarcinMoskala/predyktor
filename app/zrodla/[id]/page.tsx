import Link from "next/link";
import { notFound } from "next/navigation";
import { ExternalLink } from "lucide-react";
import { analyst, outlet, outlets, outletSubject, outletYears, signed } from "@/lib/dane";
import { Crumbs, fmt, MetricTile, metricKeys, SnapshotDate } from "@/components/Widok";
import { Komentuj } from "@/components/Komentarze";
import { ZnakZrodla } from "@/components/KartaZrodla";
import PredykcjeZRozkladem from "@/components/PredykcjeZRozkladem";
import { odmiana } from "@/lib/tekst";

type Props = { params: Promise<{ id: string }> };
export const generateStaticParams = () => outlets.filter(z => !z.bookId).map(z => ({ id: z.id }));
export const dynamicParams = false;
export async function generateMetadata({ params }: Props) {
  const z = outlet((await params).id);
  return { title: z ? `${z.name} (${z.kind})` : "Źródło" };
}

export default async function Page({ params }: Props) {
  const z = outlet((await params).id) ?? notFound(), s = outletSubject(z), n = z.metrics.quality.n;
  return (
    <div className="pk-page">
      <Crumbs items={[{ href: "/", label: "Ranking" }, { href: "/#zrodla", label: "Źródła" }, { label: z.name }]} />
      <header className="pk-profile">
        <ZnakZrodla z={z} size={64} />
        <div>
          <h1>{z.name}</h1>
          <p>Źródło: {z.kind}. Prognozy: {z.people.map((p, i) => <span key={p.person}>{i > 0 && ", "}<Link className="pk-inline" href={"/analitycy/" + p.person}>{analyst(p.person)?.name}</Link></span>)}.</p>
          <div className="pk-actions">
            <Komentuj cel={{ label: `Źródło: ${z.name} (${z.kind})`, entity: { type: "source", key: z.id }, kind: "feedback" }} label="Skomentuj źródło" />
            {z.url && <a className="pk-btn" href={z.url} target="_blank" rel="noreferrer">Otwórz źródło <ExternalLink size={13} /></a>}
          </div>
        </div>
        <SnapshotDate />
      </header>
      <h2 className="pk-h2">Oceny</h2>
      {z.pending > 0 && <p className="pk-fine pk-czesciowy"><b>Wynik jest częściowy.</b> Kolejne prognozy są jeszcze oceniane.</p>}
      <div className="pk-tiles">{metricKeys.map(k => <MetricTile key={k} a={z} k={k} base={s.base} person={s.person} />)}</div>

      <section className="pk-box">
        <h2 className="pk-h3">Co znaczą te liczby</h2>
        <p>Z tego źródła przeczytano {fmt(z.read)} {odmiana(z.read, "materiał", "materiały", "materiałów")} ({outletYears(z)}). Do trafności {odmiana(n, "weszła", "weszły", "weszło")} {fmt(n)} {odmiana(n, "prognoza", "prognozy", "prognoz")}. Ocena dotyczy prognoz wymienionych tu osób, a nie całego źródła.</p>
        <p>Prognoza powtórzona w kilku miejscach jest liczona tam, gdzie padła najpierw. Wynik liczymy tak samo jak u analityka.</p>
      </section>

      {z.people.length > 1 && (
        <>
          <h2 className="pk-h2">Czyje to prognozy</h2>
          <table className="pk-table">
            <thead><tr><th>Osoba</th><th className="r">Przeczytane materiały</th><th className="r">Ocenione prognozy</th><th className="r">Trafność ponad oczekiwania</th></tr></thead>
            <tbody>
              {z.people.map(p => (
                <tr key={p.person}>
                  <td><Link href={"/analitycy/" + p.person}>{analyst(p.person)?.name}</Link></td>
                  <td className="r mono">{p.read}</td><td className="r mono">{p.n}</td>
                  <td className="r">{p.score == null ? <span className="pk-muted">za mało danych</span> : <span className="mono">{signed(p.score)} pp</span>}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}

      <PredykcjeZRozkladem a={s} />
    </div>
  );
}
