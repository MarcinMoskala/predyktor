import Link from "next/link";
import { notFound } from "next/navigation";
import { ExternalLink } from "lucide-react";
import { analyst, book, boldness, dateLabel, materialUrl, outcomeInfo, pct, pts, prediction, rankInfo, predictions, predictionUrl, signed, sources, statements, statementUrl, timeLabel } from "@/lib/dane";
import Akapity from "@/components/Akapity";
import SporOcena from "@/components/SporOcena";
import { spor } from "@/lib/spory";
import { Badge, Crumbs, KindIcon } from "@/components/Widok";
import type { Prediction } from "@/lib/dane";
import { decodeId, shorten } from "@/lib/tekst";
import { Komentuj } from "@/components/Komentarze";
import { celPredykcji, dk, OCENY } from "@/lib/komentarz-cel";

type Props = { params: Promise<{ id: string }> };
// Predykcji będzie coraz więcej: nie prerenderujemy ich z góry, tylko cache'ujemy przy pierwszym wejściu.
export const generateStaticParams = () => [];
export const dynamicParams = true;
export async function generateMetadata({ params }: Props) {
  const p = prediction(decodeId((await params).id));
  return { title: p ? p.title : "Predykcja" };
}
const laterStance: Record<string, string> = { podtrzymuje: "podtrzymanie tezy", precyzuje: "doprecyzowanie tezy", zmienil: "zmiana zdania", "przyznaje-blad": "przyznanie się do błędu" };
const stance: Record<string, string> = { pierwsza: "Pierwsza wypowiedź", aktualizacja: "Aktualizacja" };

const przyczyny = { trafne: "trafne", czesciowo: "częściowo trafne", bledne: "nietrafione" };

export default async function Page({ params }: Props) {
  const p = prediction(decodeId((await params).id)) ?? notFound();
  const a = analyst(p.person)!;
  const items = p.statementIds
    .map(sid => ({ sid, s: statements[sid] }))
    .filter(x => x.s)
    .sort((x, y) => (x.s.date ?? "9999").localeCompare(y.s.date ?? "9999"));
  const pierwsza = p.sameAs ?? p.id, same = predictions.filter(q => q.id !== p.id && (q.sameAs ?? q.id) === pierwsza);
  const material = items[0] && sources[items[0].s.sourceId];
  const thesis = p.thesis ?? p.title, ocena = celPredykcji(p.id, thesis, a.id), sporny = spor(p.id);
  return (
    <div className="pk-page" {...dk(ocena)}>
      <Crumbs items={[{ href: "/", label: "Ranking" }, { href: "/analitycy/" + a.id, label: a.name }, { label: "Predykcja" }]} />
      <header className="pk-pred-head">
        <div className="pk-pred-meta">
          <Badge outcome={p.outcome} />
          <Link href={"/analitycy/" + a.id}>{a.name}</Link>
          {p.bookIds?.map(id => book(id)).filter(b => b != null).map(b => <Link key={b.id} href={"/ksiazki/" + b.id}>książka „{b.title}”</Link>)}
        </div>
        <p className="pk-kicker">Teza analityka</p>
        <h1>{thesis}</h1>
      {(p.kind === "mozliwosc" || p.kind === "opis") && <p className="pk-fine">To {p.kind === "mozliwosc" ? "możliwość" : "opis"}, nie prognoza, i nie wpływa na wynik.</p>}
        <div className="pk-actions">
          <Komentuj cel={ocena} />
          <Komentuj cel={{ ...ocena, label: `Predykcja: „${shorten(thesis, 140)}”`, kind: "feedback" }} label="Skomentuj" />
        </div>
        {p.question && p.question !== (p.thesis ?? p.title) && <p className="pk-question-old">Pytanie kontrolne: {p.question}</p>}
        {same.length > 0 && (
          <p className="pk-question-old">
            Ta sama teza w innym materiale: {same.map((q, i) => <span key={q.id}>{i ? " · " : ""}<Link href={predictionUrl(q.id)}>{q.thesis ?? q.title}</Link> ({dateLabel(q.firstDate)})</span>)}. W ocenie analityka liczy się raz.
          </p>
        )}
        {p.scenario && (
          <p className="pk-question-old">
            Część scenariusza „{p.scenario.label}” ({p.scenario.size} predykcji) – w ocenie trafności cały scenariusz waży tyle, co jedna prognoza.
            {" "}{predictions.filter(q => q.scenario?.id === p.scenario!.id && q.id !== p.id).slice(0, 6).map((q, i) => (
              <span key={q.id}>{i ? " · " : "Pozostałe: "}<Link href={predictionUrl(q.id)}>{q.thesis ?? q.title}</Link></span>
            ))}
          </p>
        )}
      </header>

      <ContextBox p={p} />

      <div className="pk-grid2">
        <section className="pk-box">
          <div className="pk-h-row"><h2 className="pk-h3">Rozstrzygnięcie</h2><Komentuj cel={ocena} ikona /></div>
          <p>{p.outcomeNote || "Brak uzasadnienia."}</p>
          {p.outcomeDate && <p className="pk-fine">Data rozstrzygnięcia: {p.outcomeDate}</p>}
          {p.correction && (
            <p className="pk-fine pk-correction">
              {p.outcomeBeforeCorrection && p.outcomeBeforeCorrection !== p.outcome ? "Ocena zmieniona" : "Wpis uzupełniony"} {dateLabel(p.correction.date)} po {p.correction.recheck ? "ponownej kontroli" : "zgłoszeniu czytelnika"}: {p.correction.reason}
              {p.outcomeBeforeCorrection && <> Wcześniej: <b>{outcomeInfo[p.outcomeBeforeCorrection].label}</b>.</>}
            </p>
          )}
          {p.audit?.before && (
            <p className="pk-fine pk-correction">
              Ocena zmieniona {dateLabel(p.audit.date)} w audycie, który rozlicza tezy wyłącznie faktami{p.audit.context ? " i w kontekście całej wypowiedzi" : ""}. Wcześniej: <b>{outcomeInfo[p.audit.before].label}</b>. {p.audit.reason}
            </p>
          )}
          {p.outcomeV1 && !p.audit?.before && !p.correction && (
            <p className="pk-fine">
              Pierwsza (jawna) ocena: <b>{outcomeInfo[p.outcomeV1].label}</b>. Ślepa ocena, wykonana bez wiedzy o autorze, dała inny wynik – obowiązuje ślepa.
            </p>
          )}
          {p.blindOutcomeUnverified && (
            <p className="pk-fine">
              Ślepa ocena bez dostępu do wyszukiwarki wskazała: <b>{outcomeInfo[p.blindOutcomeUnverified].label}</b>. Do czasu weryfikacji obowiązuje ocena sprawdzona w źródłach.
            </p>
          )}
          {p.audit?.causes && (
            <p className="pk-fine"><b>Podane przyczyny: {przyczyny[p.audit.causes.verdict]}.</b> {p.audit.causes.note} Nie wpływa to na wynik.</p>
          )}
          {p.audit && p.audit.facts.length > 0 ? (
            <>
              <h3 className="pk-h4">Fakty, które o tym decydują</h3>
              <ul className="pk-fakty">
                {p.audit.facts.map((f, i) => (
                  <li key={i}>{f.fact} <a href={f.url} target="_blank" rel="noreferrer">{f.title || "źródło"}<ExternalLink size={12} /></a></li>
                ))}
              </ul>
            </>
          ) : p.evidence.length > 0 && (
            <>
              <h3 className="pk-h4">Źródła rozstrzygnięcia</h3>
              <ul className="pk-links">
                {p.evidence.map(e => <li key={e.url}><a href={e.url} target="_blank" rel="noreferrer">{e.title}<ExternalLink size={12} /></a></li>)}
              </ul>
            </>
          )}
          {p.verified && <p className="pk-fine">Sprawdzone jeszcze raz w niezależnym źródle: {dateLabel(p.verified)}. Sprawdzający nie wiedział, kto jest autorem prognozy.</p>}
        </section>
        <section className="pk-box">
          <div className="pk-h-row"><h2 className="pk-h3">Parametry</h2>
            <Komentuj cel={{ ...ocena, label: `Parametry predykcji: „${shorten(thesis, 120)}”`, kind: "dispute" }} ikona /></div>
          <dl className="pk-dl">
            {material?.explain && <><dt>Wyjaśnienia</dt><dd><Link href={material.bookId ? `/ksiazki/${material.bookId}/wyjasnienia` : materialUrl(material.id)}><span className="mono">{pts(material.explain.score)}</span> / 100 w {material.bookId ? "tej książce" : "tym materiale"}</Link></dd></>}
            {p.rank != null && <><dt>Ranga</dt><dd><Link href="/metodologia#ranga">{rankInfo[p.rank].label}</Link>, waga {rankInfo[p.rank].waga}</dd></>}
            <dt>Horyzont</dt><dd>{p.horizon ?? "nie podano"}</dd>
            <dt>Wypowiedzi</dt><dd className="mono">{items.length}</dd>
            <dt>Zakres dat</dt><dd>{p.firstDate === p.lastDate ? dateLabel(p.firstDate) : `${dateLabel(p.firstDate)} – ${dateLabel(p.lastDate)}`}</dd>
            <dt>Trafność analityka</dt><dd><Link href={`/analitycy/${a.id}/jakosc`}>{a.metrics.quality.score == null ? "za mało danych" : <><span className="mono">{signed(a.metrics.quality.score)}</span> pp ponad oczekiwania</>}</Link></dd>
          </dl>
        </section>
      </div>

      {sporny && <SporOcena s={sporny} cel={{ ...ocena, label: `Spór o ocenę predykcji: „${shorten(thesis, 120)}”` }} />}

      {p.later && (
        <section className="pk-box pk-later" {...dk({ label: `Co analityk mówił później: „${shorten(thesis, 100)}”`, entity: { type: "prediction", key: p.id, parentKey: a.id }, kind: "dispute" })}>
          <h2 className="pk-h3">Co analityk mówił o tym później <span className="pk-chip">{laterStance[p.later.stance]}</span></h2>
          <p>{p.later.summary}</p>
          <ul className="pk-fakty">
            {p.later.quotes.map(q => (
              <li key={q.url + q.quote}><time className="mono">{dateLabel(q.date)}</time> „{shorten(q.quote, 320)}” <a href={q.url} target="_blank" rel="noreferrer">{q.source}<ExternalLink size={12} /></a></li>
            ))}
          </ul>
          <p className="pk-fine">Późniejsze wypowiedzi pokazujemy dla pełnego obrazu. O wyniku decydują tylko fakty.</p>
        </section>
      )}

      <h2 className="pk-h2">Historia wypowiedzi</h2>
      <ol className="pk-timeline">
        {items.map(({ sid, s }) => {
          const src = sources[s.sourceId], note = p.statementNotes?.[sid];
          return (
            <li key={sid} {...dk({ label: `Wypowiedź z ${dateLabel(s.date ?? src?.date ?? null)} w predykcji „${shorten(thesis, 100)}”`, entity: { type: "statement", key: sid, parentKey: p.id }, kind: "dispute" })}>
              <i aria-hidden />
              {src?.kind === "book" && s.context ? (
                <div className="pk-tl-card pk-tl-book">
                  <div className="pk-tl-top">
                    <time className="mono">{dateLabel(s.date)}</time>
                  </div>
                  <div className="pk-tl-src"><KindIcon kind="book" label={false} /> <span>{src.title}</span> · <span>{s.chapter}</span>{s.section && <> · <span>{s.section}</span></>}</div>
                  <Akapity text={s.context.paragraph} quote={s.quote} />
                  {note?.interpretation && <p className="pk-tl-int"><b>Jak interpretujemy:</b> {note.interpretation}</p>}
                  <Link className="pk-link" href={statementUrl(sid)}>Szczegóły wypowiedzi</Link>
                </div>
              ) : (
              <Link href={statementUrl(sid)} className="pk-tl-card">
                <div className="pk-tl-top">
                  <time className="mono">{dateLabel(s.date ?? src?.date ?? null)}</time>
                  {note && <span className="pk-chip">{stance[note.stance] ?? note.stance}</span>}
                </div>
                {src && (
                  <div className="pk-tl-src">
                    <KindIcon kind={src.kind} label={false} /> <span>{src.publisher ?? "nieznany wydawca"}</span> · <span>{src.title}</span>
                    {src.kind === "video" && s.time != null && <span className="mono"> · {timeLabel(s.time)}</span>}
                  </div>
                )}
                <q>{shorten(s.quote, 240)}</q>
                {(note?.interpretation || s.interpretation) && (
                  <p className="pk-tl-int"><b>Jak interpretujemy:</b> {note?.interpretation ?? s.interpretation}</p>
                )}
              </Link>
              )}
            </li>
          );
        })}
      </ol>
    </div>
  );
}

const confLabel: Record<string, string> = { wysoka: "wysoka", srednia: "średnia", niska: "niska" };

/** Tło: jak wyglądała sytuacja w dniu pierwszej wypowiedzi i na ile teza była wtedy oczywista. */
function ContextBox({ p }: { p: Prediction }) {
  if (p.prior == null && !p.priorContext) return null;
  const b = boldness(p.prior);
  const cel = { label: `Szansa i kontekst w dniu wypowiedzi: „${shorten(p.thesis ?? p.title, 120)}”`, entity: { type: "prediction", key: p.id, parentKey: p.person }, path: OCENY, kind: "dispute" as const };
  return (
    <section className="pk-box pk-context" {...dk(cel)}>
      <div className="pk-h-row"><h2 className="pk-h3">Kontekst w chwili wypowiedzi ({dateLabel(p.firstDate, true)})</h2><Komentuj cel={cel} ikona /></div>
      {p.prior != null && (
        <div className="pk-prior">
          <strong className="mono">{pct(p.prior)}</strong>
          <span>
            szans mógł dać tej tezie dobrze poinformowany obserwator w dniu pierwszej wypowiedzi
            {b && <> · teza <span className={"pk-chip tone-" + b.tone}>{b.label}</span></>}
            {p.priorConfidence && <> · pewność oszacowania: {confLabel[p.priorConfidence] ?? p.priorConfidence}</>}
          </span>
        </div>
      )}
      {p.priorContext && <p>{p.priorContext}</p>}
      {p.priorReference && p.priorReference.length > 0 ? (
        <>
          <h3 className="pk-h4">Źródła z tamtego czasu</h3>
          <ul className="pk-links">
            {p.priorReference.map(r => (
              <li key={r.url}><a href={r.url} target="_blank" rel="noreferrer">{r.title}{r.date ? ` (${r.date})` : ""}<ExternalLink size={12} /></a></li>
            ))}
          </ul>
        </>
      ) : (
        <p className="pk-fine">Nie znaleźliśmy jeszcze źródła z tamtego czasu potwierdzającego to oszacowanie – opiera się ono na wiedzy szacującego o ówczesnej sytuacji.</p>
      )}
      <p className="pk-fine">
        {p.priorBlind && "Szansę oszacowano osobno, bez podawania wyniku. "}
        {p.priorRaw != null && pct(p.priorRaw) !== pct(p.prior ?? null) && `Pierwotne oszacowanie: ${pct(p.priorRaw)}; poprawiliśmy je wspólnym dla wszystkich przelicznikiem, bo szanse szacowano zbyt ostrożnie. `}Ocena trafności porównuje wynik z tą szansą: trafienie tezy z szansą {pct(p.prior ?? null)} daje {p.prior != null ? signed(Math.round(100 * (1 - p.prior))) : "—"} pp,
        pudło {p.prior != null ? signed(-Math.round(100 * p.prior)) : "—"} pp. <Link href="/metodologia#jakosc">Jak to liczymy</Link>
      </p>
    </section>
  );
}
