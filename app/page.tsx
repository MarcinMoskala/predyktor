import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { analysts, REPO } from "@/lib/dane";
import { Komentuj } from "@/components/Komentarze";
import { Avatar, MetricTile, metricKeys, SnapshotDate } from "@/components/Widok";

export default function Page() {
  return (
    <div className="pk-page">
      <section className="pk-hero">
        <SnapshotDate />
        <h1>Ranking analityków geopolitycznych</h1>
        <p>
          Predyktor zbiera prognozy, które analitycy wypowiadają w artykułach i filmach, sprawdza je z późniejszymi wydarzeniami
          i ocenia trzy rzeczy: <b>czy sprawdzają się częściej, niż można było oczekiwać</b> w dniu wypowiedzi, <b>czy są sformułowane jasno</b> i <b>jak często</b> analityk stawia śmiałe, nieoczywiste tezy.
          Kliknij analityka, by zobaczyć jego predykcje, albo ocenę, by zobaczyć, skąd się wzięła.
        </p>
        <div className="pk-actions">
          <Link className="pk-link" href="/jak-oceniamy">Jak oceniamy <ChevronRight size={14} /></Link>
          <Komentuj cel={{ label: "Ranking analityków (strona główna)", entity: { type: "ranking", key: "glowny" }, kind: "feedback" }} label="Skomentuj ranking" />
        </div>
      </section>
      <div className="pk-stack">
        {analysts.map(a => (
          <section key={a.id} className="pk-card">
            <Link href={"/analitycy/" + a.id} className="pk-card-head">
              <Avatar id={a.id} />
              <span>
                <strong>{a.name}</strong>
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
      <aside className="pk-open">
        <div>
          <strong>Brakuje kogoś w rankingu?</strong>
          <p>Predyktor to publiczny projekt otwartoźródłowy. Każdy może sprawdzić dane i metodę, a także dodać kolejnego analityka jednym poleceniem, na własnej subskrypcji Claude lub ChatGPT.</p>
        </div>
        <span className="pk-actions">
          <Link className="pk-btn solid" href="/wspoltworz">Dodaj analityka</Link>
          <a className="pk-btn" href={REPO} target="_blank" rel="noreferrer">GitHub</a>
        </span>
      </aside>
      <p className="pk-fine">
        Oceny opisują wypowiedzi z ocenionych materiałów, a nie całą działalność analityka. Trafność podajemy z 90-procentowym przedziałem niepewności: gdy przedziały dwóch analityków się nakładają, różnica między nimi nie jest rozstrzygnięta. Gdy przedział obejmuje zero, nie wiadomo, czy analityk trafia częściej, niż można było oczekiwać. Rozstrzygnięcia ustalał oceniający, który nie znał autorów tez.
      </p>
    </div>
  );
}
