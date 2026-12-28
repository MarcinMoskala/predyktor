import Link from "next/link";
import { BookOpen, FileText, Play, ChevronRight, CalendarDays } from "lucide-react";
import { Komentuj } from "@/components/Komentarze";
import Przewaga from "@/components/Centyl";
import { ciTekst, Meter } from "@/components/Miary";
import { dk } from "@/lib/komentarz-cel";
import { fmt } from "@/lib/tekst";
import { dateLabel, metricInfo, outcomeInfo, palette, signed, snapshot, type MetricKey, type Metrics, type Outcome, type SourceKind } from "@/lib/dane";

export { fmt, Meter };
export const metricSlug: Record<MetricKey, string> = { jakosc: "jakosc", wyjasnienia: "wyjasnienia", czestotliwosc: "czestotliwosc" };
export const metricKeys: MetricKey[] = ["jakosc", "wyjasnienia", "czestotliwosc"];
export const outcomeKeys = Object.keys(outcomeInfo) as Outcome[];

export function Avatar({ id, size = 44 }: { id: string; size?: number }) {
  const p = palette[id] ?? { initials: "?", color: "#576c74", tint: "#e8eeee" };
  return <span className="pk-avatar" style={{ background: p.tint, color: p.color, width: size, height: size, fontSize: size * 0.36 }} aria-hidden>{p.initials}</span>;
}

export function Badge({ outcome }: { outcome: Outcome }) {
  const o = outcomeInfo[outcome];
  return <span className={"pk-badge tone-" + o.tone} title={o.desc}>{o.label}</span>;
}

const kinds = { video: { Icon: Play, name: "Wideo" }, article: { Icon: FileText, name: "Artykuł" }, book: { Icon: BookOpen, name: "Książka" } };
export function KindIcon({ kind, size = 15, label = true }: { kind: SourceKind; size?: number; label?: boolean }) {
  const { Icon, name } = kinds[kind];
  return <span className="pk-kind" title={name}><Icon size={size} />{label && name}</span>;
}

export function Crumbs({ items }: { items: { href?: string; label: string }[] }) {
  return (
    <nav className="pk-crumbs" aria-label="Ścieżka">
      {items.map((it, i) => (
        <span key={i}>
          {i > 0 && <ChevronRight size={13} />}
          {it.href ? <Link href={it.href}>{it.label}</Link> : <span aria-current="page">{it.label}</span>}
        </span>
      ))}
    </nav>
  );
}

export function SnapshotDate() {
  return <span className="pk-date"><CalendarDays size={14} />stan na {dateLabel(snapshot, true)}</span>;
}

/** Analityk, książka albo źródło – wszystko, co ma nazwę i miary. */
type Rated = { name: string; pending?: number; metrics: Metrics };
/** Przy ocenach, których nie da się rozliczyć faktami. */
export const Subiektywna = () => <span className="pk-chip pk-subiektywna">ocena subiektywna</span>;
/** Znaczek przy analityku, którego tezy są jeszcze w trakcie oceny. */
export const Czesciowy = ({ a }: { a: { pending: number } }) => a.pending > 0 ? <span className="pk-chip tone-neutral">wynik częściowy</span> : null;

export function metricValue(a: Rated, key: MetricKey): number | null {
  return key === "jakosc" ? a.metrics.quality.score : key === "wyjasnienia" ? a.metrics.explain.score : a.metrics.frequency.score;
}
export function metricSub(a: Rated, key: MetricKey): string {
  const m = a.metrics;
  if (key === "jakosc") return m.quality.n ? `trafność ${m.quality.hitRate}% przy oczekiwanej ${m.quality.expectedRate}% · ${m.quality.n} ocenionych tez` : "";
  if (key === "wyjasnienia") return `z ${m.explain.theses} głównych tez w ${fmt(m.explain.words)} słowach`;
  const c = m.frequency.classes;
  return `${c.smiala} z ${c.smiala + c.umiarkowana + c.oczywista} sprawdzalnych tez miało w dniu wypowiedzi najwyżej 35% szans`;
}
export function metricMissing(a: Rated, key: MetricKey): string {
  if (key === "jakosc") return `Za mało ocenionych tez, żeby podać trafność (${a.metrics.quality.n}, potrzeba co najmniej 8).`;
  if (key === "wyjasnienia") return `Za mało ocenionych materiałów (${a.metrics.explain.n}, potrzeba co najmniej 8).`;
  if (a.pending) return "Policzymy, gdy ocenimy wszystkie tezy tego analityka.";
  return "Za mało sprawdzalnych tez z materiałów przeczytanych w całości (potrzeba co najmniej 8).";
}

/** Przedział niepewności oceny trafności (90%) jako tekst. */
export const ciLabel = (a: Rated) => ciTekst(a.metrics.quality.ci);

/** Odsetek trafionych tez: sama trafność, bez odniesienia do tego, czego można było oczekiwać. Stoi w rankingu obok przewagi. */
export function TrafioneTile({ a }: { a: Rated & { id: string } }) {
  const q = a.metrics.quality, color = palette[a.id]?.color ?? "#385d9a";
  return (
    <div className="pk-tile-wrap">
      <Link href={`/analitycy/${a.id}/${metricSlug.jakosc}`} className={"pk-tile" + (q.score == null ? " is-null" : "")}>
        <span className="pk-tile-label">Trafione tezy</span>
        {q.score == null ? (
          <>
            <strong className="pk-tile-null">za mało danych</strong>
            <Meter value={null} color={color} />
          </>
        ) : (
          <>
            <strong className="pk-tile-value"><span className="mono">{fmt(q.hitRate!)}</span><em>%</em></strong>
            <Meter value={q.hitRate} color={color} />
            <small className="pk-tile-note mono">z {q.n} ocenionych tez · oczekiwano {q.expectedRate}%</small>
          </>
        )}
        <span className="pk-tile-q">Jaka część tez się sprawdziła? Te same wagi co w przewadze: ważniejsze tezy liczą się mocniej.</span>
        <span className="pk-tile-more">Szczegóły oceny <ChevronRight size={13} /></span>
      </Link>
    </div>
  );
}

export function MetricTile({ a, k, compact = false, base = "/analitycy/" + a.id, person = a.id }: { a: Rated & { id: string }; k: MetricKey; compact?: boolean; base?: string; person?: string }) {
  const info = metricInfo[k], v = metricValue(a, k), color = palette[person]?.color ?? "#385d9a";
  const cel = { label: `${info.label} – ${a.name}`, entity: { type: "metric", key: `${a.id}/${metricSlug[k]}`, parentKey: person }, path: "scripts/zbuduj.py", kind: "dispute" as const };
  return (
    <div className="pk-tile-wrap" {...dk(cel)}>
    <Link href={`${base}/${metricSlug[k]}`} className={"pk-tile" + (v == null ? " is-null" : "")}>
      <span className="pk-tile-label">{info.label}</span>
      {info.subjective && <Subiektywna />}
      {v == null ? (
        <>
          <strong className="pk-tile-null">za mało danych</strong>
          <Meter value={null} color={color} />
          {!compact && <small className="pk-tile-note">{metricMissing(a, k)}</small>}
        </>
      ) : (
        <>
          {k === "jakosc" ? <Przewaga score={v} ci={a.metrics.quality.ci} band={a.metrics.quality.band} color={color} /> : (
            <>
              <strong className="pk-tile-value">
                <span className="mono">{fmt(v)}</span>
                <em>{k === "wyjasnienia" ? " / 100" : info.unit}</em>
              </strong>
              <Meter value={v} color={color} />
            </>
          )}
          <small className="pk-tile-note mono">{metricSub(a, k)}</small>
          {k === "jakosc" && <small className="pk-tile-note mono">{ciLabel(a)}</small>}
          {k === "wyjasnienia" && a.metrics.explain.ci[0] != null && <small className="pk-tile-note mono">90% przedział: {a.metrics.explain.ci[0]} … {a.metrics.explain.ci[1]}</small>}
          {k === "czestotliwosc" && a.metrics.frequency.per100k != null && <small className="pk-tile-note mono">tempo: {fmt(a.metrics.frequency.per100k, 1)} pkt śmiałości na 100 tys. słów</small>}
          {k === "jakosc" && (
            <small className="pk-tile-note mono">
              same rozstrzygnięte: {a.metrics.quality.hardOnly.score == null ? "za mało danych" : `${signed(a.metrics.quality.hardOnly.score)} pp`}{a.metrics.quality.unverifiable.share != null && ` · niesprawdzalnych tez: ${a.metrics.quality.unverifiable.share}%`}
            </small>
          )}
        </>
      )}
      {!compact && <span className="pk-tile-q">{info.question}</span>}
      <span className="pk-tile-more">Szczegóły oceny <ChevronRight size={13} /></span>
    </Link>
    <Komentuj cel={cel} ikona />
    </div>
  );
}
