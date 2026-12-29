import { Komentuj } from "@/components/Komentarze";
import { notFound } from "next/navigation";
import OcenyWLatach from "@/components/OcenyWLatach";
import { lata, licz, okresyZEtykiet, zakres, type Okres } from "@/lib/okresy";
import Link from "next/link";
import { sprawyOsoby } from "@/lib/ewolucja";
import { analyst, analysts, analystSubject, outletsOf, palette, periods } from "@/lib/dane";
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
  const own = outletsOf(a.id), ewolucje = sprawyOsoby(a.id);
  const wLatach = (o: Okres[]) => o.map(x => ({ ...x, m: licz(a.timeline, zakres(x.key)!) }));
  const zData = lata([a.timeline]);
  const kolejne = zData.length ? Array.from({ length: zData.at(-1)! - zData[0] + 1 }, (_, i) => String(zData[0] + i)) : []; // także lata bez tez, żeby oś była równa
  const celLat = { label: `Oceny w kolejnych latach – ${a.name}`, entity: { type: "profile", key: `${a.id}/lata`, parentKey: a.id }, path: "lib/okresy.ts", kind: "dispute" as const };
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

      {!a.pending && kolejne.length > 1 && (
        <section id="lata" className="pk-kotwica">
          <div className="pk-h-row"><h2 className="pk-h2">Oceny w kolejnych latach</h2><Komentuj cel={celLat} ikona /></div>
          <OcenyWLatach lata={wLatach(kolejne.map(r => ({ key: r, label: r })))} okresy={wLatach(okresyZEtykiet(periods))} color={palette[a.id].color} />
        </section>
      )}

      {ewolucje.length > 0 && (
        <>
          <h2 className="pk-h2">Jak zmieniało się zdanie</h2>
          <ul className="pk-ew-linki">{ewolucje.map(s => (
            <li key={s.id}><Link href={`/ewolucja/${s.id}?osoby=${a.id}`}><strong>{s.title}</strong><span>{s.people.find(p => p.person === a.id)!.summary}</span></Link></li>
          ))}</ul>
        </>
      )}

      <CoAnalizujemy a={a} />

      {own.length > 0 && (
        <>
          <h2 className="pk-h2">Własne źródła</h2>
          <p className="pk-fine">Kanały, blogi i książki tej osoby, od najlepszego wyniku. Liczba po prawej to trafność ponad oczekiwania w prognozach z danego źródła, a pod nią jest przedział niepewności.</p>
          <ul className="pk-zrodla">{own.map(z => <KartaZrodla key={z.id} z={z} person={a.id} />)}</ul>
        </>
      )}

      {!a.pending && <ProfilPrognoz a={a} />}
      {!a.pending && <Wnioski a={a} />}

      <PredykcjeZRozkladem a={analystSubject(a)} />
    </div>
  );
}
