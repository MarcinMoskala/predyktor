import { Komentuj } from "@/components/Komentarze";
import { notFound } from "next/navigation";
import { analyst, analysts, analystSubject, booksOf } from "@/lib/dane";
import { Avatar, Crumbs, Czesciowy, MetricTile, metricKeys, SnapshotDate } from "@/components/Widok";
import KartaKsiazki from "@/components/KartaKsiazki";
import PredykcjeZRozkladem from "@/components/PredykcjeZRozkladem";
import ProfilPrognoz from "@/components/ProfilPrognoz";

type Props = { params: Promise<{ id: string }> };
export const generateStaticParams = () => analysts.map(a => ({ id: a.id }));
export async function generateMetadata({ params }: Props) {
  const a = analyst((await params).id);
  return { title: a ? a.name : "Analityk" };
}

export default async function Page({ params }: Props) {
  const a = analyst((await params).id) ?? notFound();
  const own = booksOf(a.id);
  return (
    <div className="pk-page">
      <Crumbs items={[{ href: "/", label: "Ranking" }, { href: "/analitycy", label: "Analitycy" }, { label: a.name }]} />
      <header className="pk-profile">
        <Avatar id={a.id} size={64} />
        <div>
          <h1>{a.name} <Czesciowy a={a} /></h1>
          <p>{a.bio}</p>
          <div className="pk-actions"><Komentuj cel={{ label: `Analityk: ${a.name}`, entity: { type: "analyst", key: a.id }, kind: "feedback" }} label="Skomentuj profil" /></div>
        </div>
        <SnapshotDate />
      </header>
      <h2 className="pk-h2">Oceny</h2>
      {a.pending > 0 && <p className="pk-fine pk-czesciowy"><b>Wynik jest częściowy.</b> Na ocenę czeka jeszcze {a.pending} prognoz tego analityka. Nie ma ich na liście i nie wchodzą do wyników. Ocenione tezy wylosowano spośród stanowczych zapowiedzi, każdą sprawdził na razie jeden oceniający, a druga, niezależna ocena dopiero nastąpi, więc wynik może się wyraźnie zmienić.</p>}
      {a.scope && <p className="pk-fine pk-czesciowy">{a.scope}</p>}
      <div className="pk-tiles">{metricKeys.map(k => <MetricTile key={k} a={a} k={k} />)}</div>

      {own.length > 0 && (
        <>
          <h2 className="pk-h2">Książki</h2>
          <p className="pk-fine">Książki czytamy w całości i oceniamy także osobno. Ich predykcje wchodzą do oceny analityka; teza postawiona wcześniej w innym materiale liczy się w niej raz.</p>
          <ul className="pk-people">{own.map(b => <KartaKsiazki key={b.id} b={b} />)}</ul>
        </>
      )}

      {!a.pending && <ProfilPrognoz a={a} />}

      <PredykcjeZRozkladem a={analystSubject(a)} />
    </div>
  );
}
