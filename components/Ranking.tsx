"use client";
import Link from "next/link";
import { usePathname, useSearchParams } from "next/navigation";
import { Fragment, Suspense, type ReactNode } from "react";
import { ChevronRight } from "lucide-react";
import { Komentuj } from "@/components/Komentarze";
import { CiBar, ciTekst, Meter } from "@/components/Miary";
import { dk } from "@/lib/komentarz-cel";
import { czytaj, domyslny, PROG, PROGI, sortowania, uloz, zapisz, zKategoria, type Miary, type Sortowanie, type Stan, type Wiersz } from "@/lib/ranking";
import { odmiana, signed } from "@/lib/tekst";

/** Analityk w rankingu: liczby do filtrowania oraz gotowa karta z całego dorobku, zbudowana na serwerze. */
export interface Osoba extends Wiersz { color: string; avatar: ReactNode; karta: ReactNode }
interface Props { osoby: Osoba[]; kategorie: { key: string; label: string }[] }

const tez = (n: number) => `${n} ${odmiana(n, "oceniona teza", "ocenione tezy", "ocenionych tez")}`;

/** Zanim przeglądarka odczyta adres (i bez JavaScriptu), widać pełny ranking w domyślnej kolejności. */
export default function Ranking(p: Props) {
  return <Suspense fallback={<Widok {...p} stan={domyslny} />}><ZAdresu {...p} /></Suspense>;
}

function ZAdresu(p: Props) {
  const path = usePathname(), params = useSearchParams();
  const stan = czytaj(params, p.kategorie.map(k => k.key));
  // replaceState zamiast routera: filtr działa w przeglądarce, więc nie trzeba niczego pobierać z serwera.
  const zmien = (z: Partial<Stan>) => {
    const qs = zapisz({ ...stan, ...z });
    window.history.replaceState(null, "", (process.env.NEXT_PUBLIC_BASE_PATH ?? "") + path + (qs ? "?" + qs : ""));
  };
  return <Widok {...p} stan={stan} zmien={zmien} />;
}

function Widok({ osoby, kategorie, stan, zmien = () => {} }: Props & { stan: Stan; zmien?: (z: Partial<Stan>) => void }) {
  const { lista, zaMalo, bezPrzewagi } = uloz(osoby, stan);
  const kategoria = kategorie.find(k => k.key === stan.kategoria);
  const osoba = new Map(osoby.map(o => [o.id, o]));
  const nizszyProg = PROGI.filter(p => p < stan.min && zaMalo.some(x => x.m.n >= p)).at(-1);
  return (
    <section aria-label="Ranking" id="ranking" className="pk-kotwica">
      <div className="pk-toolbar pk-rank-filtry">
        <label className="pk-select">Kategoria
          <select value={stan.kategoria} onChange={e => zmien(zKategoria(stan, e.target.value))}>
            <option value="">Wszystkie</option>
            {kategorie.map(k => <option key={k.key} value={k.key}>{k.label}</option>)}
          </select>
        </label>
        <label className="pk-select">Ocenione tezy
          <select value={stan.min} onChange={e => zmien({ min: Number(e.target.value) })}>
            {PROGI.map(p => <option key={p} value={p}>co najmniej {p}</option>)}
          </select>
        </label>
        <label className="pk-select">Sortuj
          <select value={stan.sort} onChange={e => zmien({ sort: e.target.value as Sortowanie })}>
            {Object.entries(sortowania).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
          </select>
        </label>
        <label className="pk-check">
          <input type="checkbox" checked={stan.dodatnia} onChange={e => zmien({ dodatnia: e.target.checked })} />
          <span title="Cały 90-procentowy przedział niepewności leży powyżej zera">Tylko z pewną przewagą</span>
        </label>
      </div>
      <p className="pk-count" aria-live="polite">
        {lista.length} z {osoby.length} analityków{kategoria && <> · kategoria: <b>{kategoria.label}</b></>}
        {bezPrzewagi > 0 && ` · bez pewnej przewagi: ${bezPrzewagi}`}
        {zapisz(stan) && <> · <button className="pk-czysc" onClick={() => zmien(domyslny)}>wyczyść filtry</button></>}
      </p>
      <div className="pk-ranking">
        {lista.map(({ w, m }, i) => (
          <Fragment key={w.id}>
            {m.n < PROG && (i === 0 || lista[i - 1].m.n >= PROG) && (
              <div className="pk-malo">
                <h2 className="pk-h2">Mniej niż {PROG} ocenionych tez</h2>
                <p>Przy tak małej liczbie o wyniku decyduje kilka trafień, dlatego te osoby są poza główną kolejnością.</p>
              </div>
            )}
            {kategoria ? <KartaKategorii o={osoba.get(w.id)!} m={m} kategoria={kategoria} /> : <div>{osoba.get(w.id)!.karta}</div>}
          </Fragment>
        ))}
      </div>
      {!lista.length && <p className="pk-empty">Nikt nie spełnia tych warunków.</p>}
      {zaMalo.length > 0 && (
        <p className="pk-fine">
          Za mało ocenionych tez{kategoria && " w tej kategorii"}: {zaMalo.map(x => `${x.w.name} (${x.m.n})`).join(", ")}.
          {nizszyProg && <> <button className="pk-czysc" onClick={() => zmien({ min: nizszyProg })}>Pokaż od {nizszyProg} tez</button></>}
        </p>
      )}
    </section>
  );
}

function KartaKategorii({ o, m, kategoria }: { o: Osoba; m: Miary; kategoria: { key: string; label: string } }) {
  const cel = { label: `${o.name} – ${kategoria.label}`, entity: { type: "profile", key: `${o.id}/${kategoria.key}`, parentKey: o.id }, path: "scripts/zbuduj.py", kind: "dispute" as const };
  return (
    <section className="pk-card" {...dk(cel)}>
      <Link href={`/analitycy/${o.id}?dziedzina=${kategoria.key}#predykcje`} className="pk-card-head">
        {o.avatar}
        <span>
          <strong>{o.name}</strong>
          <small className="mono">{m.predictions} {odmiana(m.predictions, "predykcja", "predykcje", "predykcji")} w tej kategorii</small>
        </span>
        <span className="pk-card-go">Zobacz predykcje <ChevronRight size={14} /></span>
      </Link>
      <div className="pk-tiles">
        <Kafelek label="Trafność ponad oczekiwania" value={m.score == null ? null : signed(m.score)} unit=" pp" cel={cel}
          pasek={<CiBar score={m.score} ci={m.ci} color={o.color} />}
          opis={[`trafność ${m.hitRate}% przy oczekiwanej ${m.expectedRate}% · ${tez(m.n)}`, ciTekst(m.ci), `niesprawdzalnych tez: ${m.unverifiable}%`]} />
        <Kafelek label="Jakość wyjaśnień" value={m.explain.score} unit=" / 100"
          pasek={<Meter value={m.explain.score} color={o.color} />}
          opis={[`z ${m.explain.n} ${odmiana(m.explain.n, "materiału", "materiałów", "materiałów")}, w których ta kategoria przeważa`]} />
        <Kafelek label="Śmiałe tezy" value={m.bold} unit="%"
          pasek={<Meter value={m.bold} color={o.color} />}
          opis={[`${m.boldCount?.n} z ${m.boldCount?.of} sprawdzalnych tez miało w dniu wypowiedzi najwyżej 35% szans`]} />
      </div>
    </section>
  );
}

function Kafelek({ label, value, unit, pasek, opis, cel }: { label: string; value: string | number | null; unit: string; pasek: ReactNode; opis: string[]; cel?: Parameters<typeof Komentuj>[0]["cel"] }) {
  return (
    <div className="pk-tile-wrap">
      <div className="pk-tile pk-tile-stat">
        <span className="pk-tile-label">{label}</span>
        {value == null ? <strong className="pk-tile-null">za mało danych</strong> : (
          <>
            <strong className="pk-tile-value"><span className="mono">{value}</span><em>{unit}</em></strong>
            {pasek}
            {opis.filter(Boolean).map(t => <small key={t} className="pk-tile-note mono">{t}</small>)}
          </>
        )}
      </div>
      {cel && <Komentuj cel={cel} ikona />}
    </div>
  );
}
