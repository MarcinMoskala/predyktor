import Link from "next/link";
import { ChevronRight, FileText, Play } from "lucide-react";
import { analyst, book, outletUrl, outletYears, palette, signed, type Book, type Outlet } from "@/lib/dane";
import { odmiana } from "@/lib/tekst";

const OGOLNY = { color: "#4b5d64", tint: "#e8eeee" }; // źródło z prognozami kilku osób

/** Typograficzna okładka: tytuł na kolorze autora. */
export function Okladka({ b, size = 52 }: { b: Book; size?: number }) {
  const p = palette[b.person] ?? { color: "#576c74", tint: "#e8eeee" };
  return <span className="pk-okladka" style={{ background: p.color, color: p.tint, width: size, height: Math.round(size * 1.45), fontSize: size * 0.19 }} aria-hidden>{b.title}</span>;
}

/** Znak źródła: okładka książki albo ikona nagrania lub tekstu w kolorze osoby. */
export function ZnakZrodla({ z, size = 44 }: { z: Outlet; size?: number }) {
  const b = z.bookId ? book(z.bookId) : undefined;
  if (b) return <Okladka b={b} size={size} />;
  const p = (z.people.length === 1 ? palette[z.people[0].person] : null) ?? OGOLNY, Icon = z.media === "video" ? Play : FileText;
  return <span className="pk-znak" style={{ background: p.tint, color: p.color, width: size, height: size }} aria-hidden><Icon size={size * 0.42} /></span>;
}

/** Karta źródła. Z `person` pokazuje liczby tylko tej osoby, bez niej całego źródła. */
export default function KartaZrodla({ z, person }: { z: Outlet; person?: string }) {
  const osoba = person ? z.people.find(p => p.person === person) : undefined;
  const { n, score, ci } = osoba ?? z.metrics.quality, read = osoba?.read ?? z.read;
  const inni = z.people.filter(p => p.person !== person).map(p => analyst(p.person)?.name + (z.people.length > 1 ? ` (${p.n})` : "")).join(", ");
  return (
    <li>
      <Link href={outletUrl(z)} className="pk-zrodlo">
        <ZnakZrodla z={z} />
        <span className="pk-zrodlo-opis">
          <strong>{z.name}</strong>
          <small>{z.kind} · {outletYears(z)}</small>
          {inni && <small className="pk-zrodlo-kto">{person ? "Także: " : ""}{inni}</small>}
          <small>{z.bookId ? "cała książka" : `${read} ${odmiana(read, "przeczytany materiał", "przeczytane materiały", "przeczytanych materiałów")}`} · {n} {odmiana(n, "oceniona prognoza", "ocenione prognozy", "ocenionych prognoz")}{z.pending > 0 && " · wynik częściowy"}</small>
        </span>
        {score != null && (
          <span className="pk-zrodlo-wynik" title="Trafność ponad oczekiwania i jej 90-procentowy przedział">
            <b className="mono">{signed(score)} pp</b>
            {ci[0] != null && <small className="mono">{signed(ci[0])} … {signed(ci[1])}</small>}
          </span>
        )}
        <ChevronRight size={18} className="pk-zrodlo-dalej" />
      </Link>
    </li>
  );
}
