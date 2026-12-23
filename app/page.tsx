import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { analysts, outlets, REPO } from "@/lib/dane";
import { Komentuj } from "@/components/Komentarze";
import KartaZrodla from "@/components/KartaZrodla";
import { dk } from "@/lib/komentarz-cel";
import { Avatar, MetricTile, metricKeys, SnapshotDate, Czesciowy } from "@/components/Widok";

/** Od najwyższej trafności (przewagi nad oczekiwaniami, liczonej przed zaokrągleniem); bez oceny na końcu. */
const przewaga = ({ metrics: { quality: q } }: (typeof analysts)[number]) => q.score == null || !q.exact ? -Infinity : q.exact[0] - q.exact[1];
const ranking = [...analysts].sort((a, b) => przewaga(b) - przewaga(a));

const celZrodel = { label: "Źródła (strona główna)", entity: { type: "ranking", key: "zrodla" }, kind: "feedback" as const };

export default function Page() {
  return (
    <div className="pk-page">
      <section className="pk-hero">
        <SnapshotDate />
        <h1>Ranking analityków geopolitycznych</h1>
        <p>
          Predyktor zbiera prognozy, które analitycy wypowiadają w artykułach, nagraniach i książkach, sprawdza je z późniejszymi wydarzeniami
          i ocenia trzy rzeczy: <b>czy sprawdzają się częściej, niż można było oczekiwać</b> w dniu wypowiedzi, <b>czy są sformułowane jasno</b> i <b>jak często</b> analityk stawia śmiałe, nieoczywiste tezy.
          Kliknij analityka lub źródło, by zobaczyć predykcje, albo ocenę, by zobaczyć, skąd się wzięła.
        </p>
        <div className="pk-actions">
          <Link className="pk-link" href="/metodologia">Jak oceniamy <ChevronRight size={14} /></Link>
          <Komentuj cel={{ label: "Ranking analityków (strona główna)", entity: { type: "ranking", key: "glowny" }, kind: "feedback" }} label="Skomentuj ranking" />
        </div>
      </section>
      <div className="pk-stack">
        {ranking.map(a => (
          <section key={a.id} className="pk-card">
            <Link href={"/analitycy/" + a.id} className="pk-card-head">
              <Avatar id={a.id} />
              <span>
                <strong>{a.name} <Czesciowy a={a} /></strong>
                <small className="mono">{a.metrics.predictions} predykcji · {a.metrics.statements} wypowiedzi</small>
              </span>
              <span className="pk-card-go">Profil <ChevronRight size={14} /></span>
            </Link>
            <div className="pk-tiles">
              {metricKeys.map(k => <MetricTile key={k} a={a} k={k} />)}
            </div>
          </section>
        ))}
      </div>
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
        Oceny opisują wypowiedzi z ocenionych materiałów, a nie całą działalność analityka. Trafność podajemy z 90-procentowym przedziałem niepewności: gdy przedziały dwóch analityków się nakładają, różnica między nimi nie jest rozstrzygnięta. Gdy przedział obejmuje zero, nie wiadomo, czy analityk trafia częściej, niż można było oczekiwać. Rozstrzygnięcia ustalał oceniający, który nie znał autorów tez.
      </p>
    </div>
  );
}
