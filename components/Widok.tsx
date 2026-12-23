import Link from "next/link";
import { BookOpen, FileText, Play, ChevronRight, CalendarDays } from "lucide-react";
import { Komentuj } from "@/components/Komentarze";
import { dk } from "@/lib/komentarz-cel";
import { analysts, dateLabel, metricInfo, outcomeInfo, palette, signed, snapshot, type MetricKey, type Metrics, type Outcome, type SourceKind } from "@/lib/dane";

export const metricSlug: Record<MetricKey, string> = { jakosc: "jakosc", jasnosc: "jasnosc", czestotliwosc: "czestotliwosc" };
export const metricKeys: MetricKey[] = ["jakosc", "jasnosc", "czestotliwosc"];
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

export const fmt = (n: number | null | undefined, digits = 0) =>
  n == null ? "—" : n.toLocaleString("pl-PL", { maximumFractionDigits: digits, minimumFractionDigits: digits });

export function Meter({ value, max = 100, color }: { value: number | null; max?: number; color: string }) {
  const w = value == null ? 0 : Math.min(100, Math.max(0, (value / max) * 100));
  return (
    <div className="pk-meter" role="img" aria-label={value == null ? "brak danych" : `${fmt(value)} na skali do ${fmt(max)}`}>
      <i style={{ width: w + "%", background: color }} />
    </div>
  );
}

/** Analityk, książka albo źródło – wszystko, co ma nazwę i miary. */
type Rated = { name: string; pending?: number; metrics: Metrics };
/** Znaczek przy analityku, którego tezy są jeszcze w trakcie oceny. */
export const Czesciowy = ({ a }: { a: { pending: number } }) => a.pending > 0 ? <span className="pk-chip tone-neutral">wynik częściowy</span> : null;

export function metricValue(a: Rated, key: MetricKey): number | null {
  return key === "jakosc" ? a.metrics.quality.score : key === "jasnosc" ? a.metrics.clarity.score : a.metrics.frequency.score;
}
export function metricSub(a: Rated, key: MetricKey): string {
  const m = a.metrics;
  if (key === "jakosc") return m.quality.n ? `trafność ${m.quality.hitRate}% przy oczekiwanej ${m.quality.expectedRate}% · ${m.quality.n} ocenionych tez` : "";
  if (key === "jasnosc") return m.clarity.statements ? `z ${m.clarity.statements} ocenionych wypowiedzi` : "";
  const c = m.frequency.classes;
  return m.frequency.statements ? `${c.smiala} śmiałych, ${c.umiarkowana} umiarkowanych, ${c.oczywista} oczywistych tez w ${fmt(m.frequency.analystWords)} słowach` : "";
}
export function metricMissing(a: Rated, key: MetricKey): string {
  if (key === "jakosc") return `Za mało ocenionych tez, żeby podać trafność (${a.metrics.quality.n}, potrzeba co najmniej 8).`;
  if (key === "jasnosc") return "Brak wypowiedzi ocenionych pod kątem jasności.";
  if (a.pending) return "Policzymy, gdy ocenimy wszystkie tezy tego analityka.";
  return "Liczymy tylko na materiałach przeczytanych w całości (transkrypcje wideo, pełne artykuły). Nie ma ich jeszcze dla tego analityka.";
}
/** Maksimum skali dla częstotliwości: najwyższy wynik wśród analityków (min. 10), by paski były czytelne. */
export function frequencyMax() {
  return Math.max(10, ...analysts.map(a => a.metrics.frequency.score ?? 0));
}

/** Przedział niepewności oceny trafności (90%) jako tekst. */
export const ciLabel = (a: Rated) => {
  const [lo, hi] = a.metrics.quality.ci;
  return lo == null ? "" : `90% przedział: ${signed(lo)} … ${signed(hi)} pp`;
};

export function MetricTile({ a, k, compact = false, base = "/analitycy/" + a.id, person = a.id }: { a: Rated & { id: string }; k: MetricKey; compact?: boolean; base?: string; person?: string }) {
  const info = metricInfo[k], v = metricValue(a, k), color = palette[person]?.color ?? "#385d9a";
  const cel = { label: `${info.label} – ${a.name}`, entity: { type: "metric", key: `${a.id}/${metricSlug[k]}`, parentKey: person }, path: "scripts/zbuduj.py", kind: "dispute" as const };
  return (
    <div className="pk-tile-wrap" {...dk(cel)}>
    <Link href={`${base}/${metricSlug[k]}`} className={"pk-tile" + (v == null ? " is-null" : "")}>
      <span className="pk-tile-label">{info.label}</span>
      {v == null ? (
        <>
          <strong className="pk-tile-null">za mało danych</strong>
          <Meter value={null} color={color} />
          {!compact && <small className="pk-tile-note">{metricMissing(a, k)}</small>}
        </>
      ) : (
        <>
          <strong className="pk-tile-value">
            <span className="mono">{k === "jakosc" ? signed(v) : fmt(v, k === "czestotliwosc" ? 1 : 0)}</span>
            <em>{k === "jasnosc" ? " / 100" : " " + info.unit}</em>
          </strong>
          {k === "jakosc" ? <CiBar a={a} color={color} /> : <Meter value={v} max={k === "czestotliwosc" ? frequencyMax() : 100} color={color} />}
          <small className="pk-tile-note mono">{metricSub(a, k)}</small>
          {k === "jakosc" && <small className="pk-tile-note mono">{ciLabel(a)}</small>}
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

/** Pasek przewagi: oś od −30 do +30 pp, kreska w zerze (= trafność zgodna z oczekiwaniami), odcinek = przedział 90%. */
export function CiBar({ a, color }: { a: Rated; color: string }) {
  const q = a.metrics.quality, R = 30;
  const x = (v: number) => Math.min(100, Math.max(0, ((v + R) / (2 * R)) * 100));
  const [lo, hi] = q.ci;
  return (
    <div className="pk-cibar" role="img" aria-label={`przewaga ${signed(q.score)} pp, ${ciLabel(a)}`}>
      <span className="pk-cibar-zero" style={{ left: "50%" }} />
      {lo != null && hi != null && <span className="pk-cibar-ci" style={{ left: x(lo) + "%", width: x(hi) - x(lo) + "%", background: color }} />}
      {q.score != null && <span className="pk-cibar-dot" style={{ left: x(q.score) + "%", borderColor: color }} />}
    </div>
  );
}
