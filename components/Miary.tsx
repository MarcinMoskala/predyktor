import { fmt, signed } from "@/lib/tekst";

// Paski miar bez zależności od danych, więc można ich używać także w komponentach klienckich.

export type Przedzial = [number | null, number | null];
export const ciTekst = ([lo, hi]: Przedzial) => (lo == null ? "" : `90% przedział: ${signed(lo)} … ${signed(hi)} pp`);

export function Meter({ value, max = 100, color }: { value: number | null; max?: number; color: string }) {
  const w = value == null ? 0 : Math.min(100, Math.max(0, (value / max) * 100));
  return (
    <div className="pk-meter" role="img" aria-label={value == null ? "brak danych" : `${fmt(value)} na skali do ${fmt(max)}`}>
      <i style={{ width: w + "%", background: color }} />
    </div>
  );
}

/** Pasek przewagi: oś od −30 do +30 pp, kreska w zerze (= trafność zgodna z oczekiwaniami), odcinek = przedział 90%. */
export function CiBar({ score, ci, color }: { score: number | null; ci: Przedzial; color: string }) {
  const R = 30, x = (v: number) => Math.min(100, Math.max(0, ((v + R) / (2 * R)) * 100));
  const [lo, hi] = ci;
  return (
    <div className="pk-cibar" role="img" aria-label={`przewaga ${signed(score)} pp, ${ciTekst(ci)}`}>
      <span className="pk-cibar-zero" style={{ left: "50%" }} />
      {lo != null && hi != null && <span className="pk-cibar-ci" style={{ left: x(lo) + "%", width: x(hi) - x(lo) + "%", background: color }} />}
      {score != null && <span className="pk-cibar-dot" style={{ left: x(score) + "%", borderColor: color }} />}
    </div>
  );
}
