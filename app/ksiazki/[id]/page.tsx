import Link from "next/link";
import { notFound } from "next/navigation";
import { ExternalLink } from "lucide-react";
import { analyst, book, books, bookSubject, dateLabel } from "@/lib/dane";
import { Crumbs, fmt, MetricTile, metricKeys, SnapshotDate } from "@/components/Widok";
import { Komentuj } from "@/components/Komentarze";
import { Okladka } from "@/components/KartaZrodla";
import PredykcjeZRozkladem from "@/components/PredykcjeZRozkladem";
import ProfilPrognoz from "@/components/ProfilPrognoz";

type Props = { params: Promise<{ id: string }> };
export const generateStaticParams = () => books.map(b => ({ id: b.id }));
export const dynamicParams = false;
export async function generateMetadata({ params }: Props) {
  const b = book((await params).id);
  return { title: b ? `„${b.title}” – ${b.author}` : "Książka" };
}

export default async function Page({ params }: Props) {
  const b = book((await params).id) ?? notFound(), a = analyst(b.person), s = bookSubject(b);
  return (
    <div className="pk-page">
      <Crumbs items={[{ href: "/", label: "Ranking" }, { href: "/#zrodla", label: "Źródła" }, { label: b.title }]} />
      <header className="pk-profile">
        <Okladka b={b} size={72} />
        <div>
          <h1>{b.title}</h1>
          <p>{b.subtitle && <>{b.subtitle}. </>}{a ? <Link className="pk-inline" href={"/analitycy/" + a.id}>{b.author}</Link> : b.author}, {b.date.slice(0, 4)}</p>
          <div className="pk-actions">
            <Komentuj cel={{ label: `Analiza książki: „${b.title}”`, entity: { type: "book", key: b.id, parentKey: b.person }, kind: "feedback" }} label="Skomentuj analizę książki" />
            <a className="pk-btn" href={b.url} target="_blank" rel="noreferrer">Strona książki <ExternalLink size={13} /></a>
          </div>
        </div>
        <SnapshotDate />
      </header>
      <h2 className="pk-h2">Oceny</h2>
      <div className="pk-tiles">{metricKeys.map(k => <MetricTile key={k} a={{ ...b, name: `„${b.title}”` }} k={k} base={s.base} person={b.person} />)}</div>

      <section className="pk-box">
        <h2 className="pk-h3">Jak oceniliśmy tę książkę</h2>
        <p>Przeczytana w całości: {fmt(b.words)} słów w {fmt(b.paragraphs)} akapitach. Każda prognoza opiera się na pełnych akapitach, w których padła, a osobna kontrola sprawdziła, czy te akapity naprawdę ją zawierają. Wyniki ustalał oceniający, który nie znał ani autora, ani tytułu. Szanse z dnia wypowiedzi oszacowano osobno, bez podawania wyniku.</p>
        {b.pending > 0 && <p><b>Wynik jest częściowy.</b> {b.pending} prognoz warunkowych i ostrożnych czeka jeszcze na ocenę. Nie ma ich na liście i nie wchodzą do wyników, więc oceny mogą się zmienić.</p>}
        {b.frame && <p>{b.frame}</p>}
        <p>Prognozy, w których autor tylko dopuszcza możliwość („może”, „niewykluczone”) albo stawia warunek, który się nie spełnił, mają wynik „nierozstrzygalna”: nie są ani trafieniem, ani pudłem.</p>
        <p className="pk-fine">{b.trimmed ? "Ocenialiśmy pełne akapity, ale pokazujemy z nich tylko zdania potrzebne do zrozumienia prognozy, a „[…]” oznacza pominięte miejsca. Przytaczamy je" : "Akapity przytaczamy"} na prawach cytatu, w celu analizy każdej prognozy; prawa do tekstu mają autor i wydawca. {b.dateNote ?? `Datą prognoz jest data wydania: ${dateLabel(b.date, true)}.`} ISBN {b.isbn}, {b.publisher}.</p>
      </section>

      <ProfilPrognoz a={{ ...b, name: `„${b.title}”` }} person={b.person} />
      <PredykcjeZRozkladem a={s} />
    </div>
  );
}
