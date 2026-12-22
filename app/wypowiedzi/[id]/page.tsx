import Link from "next/link";
import { notFound } from "next/navigation";
import { Check, ExternalLink, X } from "lucide-react";
import { analyst, criteria, dateLabel, predictionOfStatement, predictionUrl, sources, statements, timeLabel, youtubeEmbed, youtubeLink } from "@/lib/dane";
import Akapity from "@/components/Akapity";
import { Badge, Crumbs, KindIcon } from "@/components/Widok";
import { decodeId, findQuote, shorten } from "@/lib/tekst";

type Props = { params: Promise<{ id: string }> };
// Wypowiedzi mogą liczyć tysiące: renderujemy na żądanie i cache'ujemy.
export const generateStaticParams = () => [];
export const dynamicParams = true;
export async function generateMetadata({ params }: Props) {
  const s = statements[decodeId((await params).id)];
  return { title: s ? shorten(s.claim || s.quote, 70) : "Wypowiedź" };
}

function Quote({ s }: { s: (typeof statements)[string] }) {
  const c = s.context;
  if (!c) return <blockquote className="pk-quote"><mark>{s.quote}</mark></blockquote>;
  if (s.chapter) return <div className="pk-context"><Akapity text={c.paragraph} quote={s.quote} /></div>;
  const hit = findQuote(c.paragraph, s.quote);
  return (
    <div className="pk-context">
      {c.before && <p className="pk-ctx-dim">{c.before}</p>}
      <p className="pk-ctx-main">
        {hit ? <>{c.paragraph.slice(0, hit[0])}<mark>{c.paragraph.slice(hit[0], hit[1])}</mark>{c.paragraph.slice(hit[1])}</> : <mark>{c.paragraph}</mark>}
      </p>
      {c.after && <p className="pk-ctx-dim">{c.after}</p>}
    </div>
  );
}

export default async function Page({ params }: Props) {
  const s = statements[decodeId((await params).id)] ?? notFound();
  const src = sources[s.sourceId], a = analyst(s.person), pred = predictionOfStatement(s.id);
  const embed = src?.kind === "video" ? youtubeEmbed(src, s.time) : null;
  return (
    <div className="pk-page">
      <Crumbs items={[
        { href: "/", label: "Ranking" },
        ...(a ? [{ href: "/analitycy/" + a.id, label: a.name }] : []),
        ...(pred ? [{ href: predictionUrl(pred.id), label: "Predykcja" }] : []),
        { label: "Wypowiedź" },
      ]} />
      <header className="pk-pred-head">
        <div className="pk-pred-meta">
          {src && <KindIcon kind={src.kind} />}
          <span>{dateLabel(s.date ?? src?.date ?? null, true)}</span>
          {a && <Link href={"/analitycy/" + a.id}>{a.name}</Link>}
        </div>
        {s.claim ? <><h1 className="pk-quote-title">{s.claim}</h1><p className="pk-claim-note">Parafraza redakcji · {s.chapter ? "pełne akapity z książki poniżej" : "dosłowny cytat poniżej"}</p></> : <h1 className="pk-quote-title">„{shorten(s.quote, 180)}”</h1>}
      </header>

      {src && (
        <section className="pk-box pk-source">
          <div>
            <small>Źródło</small>
            <strong>{src.title}</strong>
            <span>{s.chapter ? <>{s.chapter}{s.section && <> · {s.section}</>} · akapit {s.context?.index} · </> : <>{src.publisher ?? "nieznany wydawca"} · </>}{dateLabel(src.date)}</span>
          </div>
          {src.bookId ? <Link className="pk-btn" href={"/ksiazki/" + src.bookId}>Ocena całej książki</Link>
            : <a className="pk-btn" href={src.url} target="_blank" rel="noreferrer">Otwórz oryginał <ExternalLink size={13} /></a>}
        </section>
      )}

      <h2 className="pk-h2">{s.chapter ? "Akapity, w których padła prognoza" : "Cytat w kontekście"}</h2>
      {embed && src && (
        <div className="pk-video">
          <div className="pk-embed"><iframe src={embed} title={src.title} loading="lazy" allow="accelerometer; encrypted-media; picture-in-picture" allowFullScreen referrerPolicy="strict-origin-when-cross-origin" /></div>
          <p>
            {s.time != null && <><span className="mono pk-ts">{timeLabel(s.time)}</span> · </>}
            <a href={youtubeLink(src, s.time)} target="_blank" rel="noreferrer">otwórz w YouTube w tym miejscu <ExternalLink size={12} /></a>
          </p>
        </div>
      )}
      <Quote s={s} />
      {src?.kind === "video" && <p className="pk-fine">Transkrypcja to automatyczne napisy YouTube, bez interpunkcji i z możliwymi błędami rozpoznawania mowy. Cytat dopasowujemy bez uwzględnienia wielkości liter i znaków interpunkcyjnych.</p>}

      {s.interpretation && (
        <section className="pk-box">
          <h2 className="pk-h3">Jak interpretujemy</h2>
          <p>{s.interpretation}</p>
        </section>
      )}

      <h2 className="pk-h2">Jasność wypowiedzi {s.clarityScore != null && <span className="pk-h2-val mono">{s.clarityScore} / 100</span>}</h2>
      {s.clarity ? (
        <ul className="pk-checks">
          {criteria.map(c => {
            const [ok, why] = s.clarity![c.key] ?? [false, ""];
            return (
              <li key={c.key} className={ok ? "ok" : "no"}>
                <span className="pk-tick" aria-label={ok ? "spełnione" : "niespełnione"}>{ok ? <Check size={14} /> : <X size={14} />}</span>
                <span><b>{c.label}</b><small>{c.question}</small>{why && <em>{why}</em>}</span>
              </li>
            );
          })}
        </ul>
      ) : <p className="pk-fine">Ta wypowiedź nie ma jeszcze oceny jasności.</p>}

      <dl className="pk-dl pk-box">
        <dt>Pewność</dt><dd>{s.certaintyWords ?? (s.certainty ? String(s.certainty) : "nie wyrażono wprost")}</dd>
        <dt>Horyzont</dt><dd>{s.horizon ?? "nie podano"}</dd>
        {pred && <><dt>Predykcja</dt><dd><Link href={predictionUrl(pred.id)}>{pred.title}</Link> <Badge outcome={pred.outcome} /></dd></>}
        {a && <><dt>Analityk</dt><dd><Link href={"/analitycy/" + a.id}>{a.name}</Link></dd></>}
      </dl>
    </div>
  );
}
