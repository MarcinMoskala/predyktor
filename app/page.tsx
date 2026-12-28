import { Fragment } from "react";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { analysts, domainKeys, outlets, palette, periods, REPO, type Analyst } from "@/lib/dane";
import { Komentuj } from "@/components/Komentarze";
import Ranking, { type Osoba } from "@/components/Ranking";
import KartaZrodla from "@/components/KartaZrodla";
import { dk } from "@/lib/komentarz-cel";
import { lata, okresyZEtykiet } from "@/lib/okresy";
import { Avatar, MetricTile, metricKeys, SnapshotDate, Czesciowy, TrafioneTile } from "@/components/Widok";

const osoby: Osoba[] = analysts.map(a => {
  const { quality: q, explain, frequency, profile } = a.metrics;
  return {
    id: a.id, name: a.name, color: palette[a.id].color, avatar: <Avatar id={a.id} />, karta: <Karta a={a} />, os: a.timeline, otwarte: a.metrics.kinds.otwarte, czeka: a.pending > 0,
    total: {
      score: q.score, ci: q.ci, band: q.band, exact: q.exact, hitRate: q.hitRate, expectedRate: q.expectedRate, n: q.n, predictions: a.metrics.predictions,
      unverifiable: q.unverifiable.share, explain: { score: explain.score, n: explain.n }, bold: frequency.score,
      boldCount: { n: frequency.classes.smiala, of: frequency.classes.smiala + frequency.classes.umiarkowana + frequency.classes.oczywista },
    },
    domains: Object.fromEntries((profile?.domains ?? []).map(d => [d.key, {
      score: d.enough ? d.score : null, ci: d.ci, band: d.band, exact: d.exact, hitRate: d.hitRate, expectedRate: d.expectedRate, n: d.n, predictions: d.predictions,
      unverifiable: d.unverifiable, explain: d.explain, bold: d.bold.share, boldCount: { n: d.bold.n, of: d.bold.of },
    }])),
  };
});
/** Kategorie od tej, w której jest najwięcej predykcji. */
const licznik = new Map<string, { key: string; label: string; n: number }>();
for (const d of analysts.flatMap(a => a.metrics.profile?.domains ?? []))
  licznik.set(d.key, { key: d.key, label: d.label, n: (licznik.get(d.key)?.n ?? 0) + d.predictions });
const kategorie = [...licznik.values()].sort((a, b) => b.n - a.n).map(({ key, label }) => ({ key, label }));

const celZrodel = { label: "Źródła (strona główna)", entity: { type: "ranking", key: "zrodla" }, kind: "feedback" as const };

export default function Page() {
  return (
    <div className="pk-page">
      <section className="pk-hero">
        <SnapshotDate />
        <h1>Ranking analityków geopolitycznych</h1>
        <p>
          Predyktor zbiera prognozy, które analitycy wypowiadają w artykułach, nagraniach i książkach, sprawdza je z późniejszymi wydarzeniami
          i ocenia trzy rzeczy: <b>czy sprawdzają się częściej, niż można było oczekiwać</b> w dniu wypowiedzi, <b>ile można się nauczyć</b> z tego, jak są uzasadniane, i <b>jaka część tez</b> analityka jest śmiała, czyli nieoczywista w dniu wypowiedzi.
          To, czy prognozy się sprawdziły, rozliczają fakty. <b>Jakość wyjaśnień to ocena subiektywna.</b>{" "}
          Kliknij analityka lub źródło, by zobaczyć predykcje, albo ocenę, by zobaczyć, skąd się wzięła.
        </p>
        <div className="pk-actions">
          <Link className="pk-link" href="/metodologia">Jak oceniamy <ChevronRight size={14} /></Link>
          <Komentuj cel={{ label: "Ranking analityków (strona główna)", entity: { type: "ranking", key: "glowny" }, kind: "feedback" }} label="Skomentuj ranking" />
        </div>
      </section>
      <Ranking osoby={osoby} kategorie={kategorie} dziedziny={domainKeys}
        lata={lata(analysts.map(a => a.timeline)).reverse().map(r => ({ key: String(r), label: String(r) }))} okresy={okresyZEtykiet(periods).reverse()} />
      {outlets.length > 0 && (
        <section id="zrodla" className="pk-kotwica" {...dk(celZrodel)}>
          <span id="ksiazki" className="pk-kotwica" /> {/* dawny adres sekcji */}
          <div className="pk-h-row"><h2 className="pk-h2">Źródła</h2><Komentuj cel={celZrodel} ikona /></div>
          <p className="pk-lead">Własne kanały, blogi i książki analityków, od najlepszego wyniku. Liczba po prawej mówi, o ile punktów procentowych częściej prognozy z danego źródła się sprawdzały, niż można było oczekiwać, a pod nią jest przedział niepewności. Redakcji i kanałów z wieloma gośćmi tu nie ma, bo znamy z nich tylko wypowiedzi kilku osób.</p>
          <ul className="pk-zrodla">{outlets.map(z => <KartaZrodla key={z.id} z={z} />)}</ul>
        </section>
      )}
      <aside className="pk-open">
        <div>
          <strong>Brakuje kogoś w rankingu albo nie ufasz ocenie?</strong>
          <p>Predyktor to publiczny projekt otwartoźródłowy. Na własnej subskrypcji Claude lub ChatGPT możesz zacząć albo pogłębić analizę wybranej osoby, także z jednego źródła, i sprawdzić, czy nasza jest dobrze zrobiona.</p>
        </div>
        <span className="pk-actions">
          <Link className="pk-btn solid" href="/wspoltworz">Zobacz instrukcję</Link>
          <a className="pk-btn" href={REPO} target="_blank" rel="noreferrer">GitHub</a>
        </span>
      </aside>
      <p className="pk-fine">
        Oceny opisują wypowiedzi z ocenionych materiałów, a nie całą działalność analityka. Trafność podajemy z 90-procentowym przedziałem niepewności: gdy przedziały dwóch analityków się nakładają, różnica między nimi nie jest rozstrzygnięta. W pojedynczej kategorii tez jest mniej, więc przedziały są szersze. Przy sortowaniu według przewagi można wybrać centyl: ranking układa się wtedy według ostrożnej (10) albo optymistycznej (90) wartości z tego przedziału. Gdy przedział obejmuje zero, nie wiadomo, czy analityk trafia częściej, niż można było oczekiwać. Rozstrzygnięcia ustalał oceniający, który nie znał autorów tez.
      </p>
    </div>
  );
}

function Karta({ a }: { a: Analyst }) {
  return (
    <section className="pk-card">
      <Link href={"/analitycy/" + a.id} className="pk-card-head">
        <Avatar id={a.id} />
        <span>
          <strong>{a.name} <Czesciowy a={a} /></strong>
          <small className="mono">{a.metrics.quality.n} ocenionych prognoz · {a.metrics.kinds.otwarte} czeka na wynik</small>
        </span>
        <span className="pk-card-go">Profil <ChevronRight size={14} /></span>
      </Link>
      <div className="pk-tiles pk-tiles-4">
        {metricKeys.map(k => <Fragment key={k}><MetricTile a={a} k={k} />{k === "jakosc" && <TrafioneTile a={a} />}</Fragment>)}
      </div>
    </section>
  );
}
