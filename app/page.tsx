import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { analysts, books, REPO } from "@/lib/dane";
import { Komentuj } from "@/components/Komentarze";
import { Okladka } from "@/components/KartaKsiazki";
import { Avatar, MetricTile, metricKeys, SnapshotDate, Czesciowy } from "@/components/Widok";

/** Od najwyższej trafności (przewagi nad oczekiwaniami, liczonej przed zaokrągleniem); bez oceny na końcu. */
const przewaga = ({ metrics: { quality: q } }: (typeof analysts)[number]) => q.score == null || !q.exact ? -Infinity : q.exact[0] - q.exact[1];
const ranking = [...analysts].sort((a, b) => przewaga(b) - przewaga(a));

export default function Page() {
  return (
    <div className="pk-page">
      <section className="pk-hero">
        <SnapshotDate />
        <h1>Ranking analityków geopolitycznych</h1>
        <p>
          Predyktor zbiera prognozy, które analitycy wypowiadają w {books.length ? "artykułach, filmach i książkach" : "artykułach i filmach"}, sprawdza je z późniejszymi wydarzeniami
          i ocenia trzy rzeczy: <b>czy sprawdzają się częściej, niż można było oczekiwać</b> w dniu wypowiedzi, <b>czy są sformułowane jasno</b> i <b>jak często</b> analityk stawia śmiałe, nieoczywiste tezy.
          Kliknij analityka{books.length ? " lub książkę" : ""}, by zobaczyć predykcje, albo ocenę, by zobaczyć, skąd się wzięła.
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
      {books.length > 0 && (
        <section id="ksiazki" className="pk-kotwica">
          <h2 className="pk-h2">Książki</h2>
          <p className="pk-lead">Książki czytamy w całości i oceniamy osobno, bo to kompletne wizje przyszłości, postawione w jednym momencie. Ich predykcje wchodzą też do oceny autora.</p>
          <div className="pk-stack">
            {books.map(b => (
              <section key={b.id} className="pk-card">
                <Link href={"/ksiazki/" + b.id} className="pk-card-head">
                  <Okladka b={b} size={44} />
                  <span>
                    <strong>{b.title}</strong>
                    <small className="mono">{b.author}, {b.date.slice(0, 4)} · {b.metrics.predictions} predykcji · {b.metrics.statements} wypowiedzi</small>
                  </span>
                  <span className="pk-card-go">Predykcje z książki <ChevronRight size={14} /></span>
                </Link>
                <div className="pk-tiles">{metricKeys.map(k => <MetricTile key={k} a={{ ...b, name: `„${b.title}”` }} k={k} base={"/ksiazki/" + b.id} person={b.person} />)}</div>
              </section>
            ))}
          </div>
        </section>
      )}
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
