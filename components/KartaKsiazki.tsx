import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { palette, signed, type Book } from "@/lib/dane";

/** Typograficzna okładka: tytuł na kolorze autora. */
export function Okladka({ b, size = 52 }: { b: Book; size?: number }) {
  const p = palette[b.person] ?? { color: "#576c74", tint: "#e8eeee" };
  return <span className="pk-okladka" style={{ background: p.color, color: p.tint, width: size, height: Math.round(size * 1.45), fontSize: size * 0.19 }} aria-hidden>{b.title}</span>;
}

/** Wiersz listy: książka z liczbą predykcji i przewagą. */
export default function KartaKsiazki({ b }: { b: Book }) {
  const q = b.metrics.quality;
  return (
    <li>
      <Link href={"/ksiazki/" + b.id}>
        <Okladka b={b} size={44} />
        <span><strong>{b.title}</strong><small>{b.author} · {b.date.slice(0, 4)}{b.subtitle ? ` · ${b.subtitle}` : ""}</small>
          <small>{q.counts.sprawdzona} sprawdzonych, {q.counts.chybiona} chybionych{q.score != null && `, trafność ${signed(q.score)} pp ponad oczekiwania`}</small></span>
        <span className="pk-stat mono">{b.metrics.predictions}<small>predykcji</small></span>
        <ChevronRight size={18} />
      </Link>
    </li>
  );
}
