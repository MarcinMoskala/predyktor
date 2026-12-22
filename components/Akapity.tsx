import { findQuote } from "@/lib/tekst";

/** Pełne akapity (oddzielone pustą linią) z wyróżnionym cytatem. */
export default function Akapity({ text, quote }: { text: string; quote: string }) {
  const parts = text.split("\n\n");
  // Cytat obejmujący cały akapit nie potrzebuje wyróżnienia: podstawą jest wszystko.
  const hits = parts.map(p => (quote.length >= p.length * 0.95 ? null : findQuote(p, quote)));
  return parts.map((p, i) => {
    const h = hits[i];
    return <p key={i} className="pk-ctx-main">{h ? <>{p.slice(0, h[0])}<mark>{p.slice(h[0], h[1])}</mark>{p.slice(h[1])}</> : p}</p>;
  });
}
