import { Komentuj } from "@/components/Komentarze";
import { notFound } from "next/navigation";
import { analyst, analysts, analystSubject, outletsOf } from "@/lib/dane";
import { Avatar, Crumbs, Czesciowy, MetricTile, metricKeys, SnapshotDate } from "@/components/Widok";
import CoAnalizujemy from "@/components/CoAnalizujemy";
import KartaZrodla from "@/components/KartaZrodla";
import PredykcjeZRozkladem from "@/components/PredykcjeZRozkladem";
import ProfilPrognoz from "@/components/ProfilPrognoz";
import Wnioski from "@/components/Wnioski";

type Props = { params: Promise<{ id: string }> };
export const generateStaticParams = () => analysts.map(a => ({ id: a.id }));
export async function generateMetadata({ params }: Props) {
  const a = analyst((await params).id);
  return { title: a ? a.name : "Analityk" };
}

export default async function Page({ params }: Props) {
  const a = analyst((await params).id) ?? notFound();
  const own = outletsOf(a.id);
  return (
    <div className="pk-page">
      <Crumbs items={[{ href: "/", label: "Ranking" }, { label: a.name }]} />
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
      {a.pending > 0 && <p className="pk-fine pk-czesciowy"><b>Wynik jest częściowy.</b> Kolejne nagrania tego analityka są jeszcze oceniane, więc wynik może się wyraźnie zmienić.</p>}
      <div className="pk-tiles">{metricKeys.map(k => <MetricTile key={k} a={a} k={k} />)}</div>

      <CoAnalizujemy a={a} />

      {own.length > 0 && (
        <>
          <h2 className="pk-h2">Najważniejsze źródła</h2>
          <p className="pk-fine">Miejsca, z których pochodzi najwięcej ocenionych prognoz. Liczba po prawej to trafność ponad oczekiwania w prognozach tej osoby z danego źródła, a pod nią jest przedział niepewności.</p>
          <ul className="pk-zrodla">{own.map(z => <KartaZrodla key={z.id} z={z} person={a.id} />)}</ul>
        </>
      )}

      {!a.pending && <ProfilPrognoz a={a} />}
      {!a.pending && <Wnioski a={a} />}

      <PredykcjeZRozkladem a={analystSubject(a)} />
    </div>
  );
}
