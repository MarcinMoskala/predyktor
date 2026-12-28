"use client";
import Link from "next/link";
import { usePathname, useSearchParams } from "next/navigation";
import { Fragment, Suspense, useEffect, useMemo, useRef, type ReactNode } from "react";
import { ChevronRight } from "lucide-react";
import { Komentuj } from "@/components/Komentarze";
import Przewaga, { CentylKontekst, nazwyCentyli } from "@/components/Centyl";
import { ciTekst, Meter } from "@/components/Miary";
import { dk } from "@/lib/komentarz-cel";
import { licz, zakres, type Okres, type OsCzasu } from "@/lib/okresy";
import { CENTYL, CENTYLE, czytaj, domyslny, PROG, PROGI, sortowania, uloz, zapisz, zKategoria, zOkresem, type Miary, type Sortowanie, type Stan, type Wiersz } from "@/lib/ranking";
import { odmiana } from "@/lib/tekst";

/** Analityk w rankingu: liczby do filtrowania oraz gotowa karta z całego dorobku, zbudowana na serwerze. */
export interface Osoba extends Wiersz { color: string; avatar: ReactNode; karta: ReactNode; /** dane do liczenia miar w wybranych latach */ os: OsCzasu; /** prognozy, na których wynik czekamy */ otwarte: number; /** ocena w toku */ czeka: boolean }
interface Props { osoby: Osoba[]; kategorie: { key: string; label: string }[]; /** klucze dziedzin w kolejności z danych osi czasu */ dziedziny: string[]; lata: Okres[]; okresy: Okres[] }

/** Te same osoby z miarami z wybranych lat. */
function zOkresu({ osoby, kategorie, dziedziny }: Props, okres: string): Osoba[] {
  const z = okres ? zakres(okres) : null;
  if (!z) return osoby;
  return osoby.map(o => {
    const razem = licz(o.os, z);
    return {
      ...o, total: o.czeka ? { ...razem, unverifiable: null, bold: null } : razem, // ocena w toku: jak w zbuduj.py
      domains: Object.fromEntries(kategorie.map(k => [k.key, licz(o.os, z, dziedziny.indexOf(k.key))] as const).filter(([, m]) => m.predictions)),
    };
  });
}

const tez = (n: number) => `${n} ${odmiana(n, "oceniona teza", "ocenione tezy", "ocenionych tez")}`;

/** Zanim przeglądarka odczyta adres (i bez JavaScriptu), widać pełny ranking w domyślnej kolejności. */
export default function Ranking(p: Props) {
  return <Suspense fallback={<Widok {...p} stan={domyslny} />}><ZAdresu {...p} /></Suspense>;
}

function ZAdresu(p: Props) {
  const path = usePathname(), params = useSearchParams();
  const stan = czytaj(params, p.kategorie.map(k => k.key), [...p.lata, ...p.okresy].map(o => o.key));
  // replaceState zamiast routera: filtr działa w przeglądarce, więc nie trzeba niczego pobierać z serwera.
  const zmien = (z: Partial<Stan>) => {
    const qs = zapisz({ ...stan, ...z });
    window.history.replaceState(null, "", (process.env.NEXT_PUBLIC_BASE_PATH ?? "") + path + (qs ? "?" + qs : ""));
  };
  return <Widok {...p} stan={stan} zmien={zmien} />;
}

function Widok({ stan, zmien = () => {}, ...p }: Props & { stan: Stan; zmien?: (z: Partial<Stan>) => void }) {
  const { osoby: wszyscy, kategorie, dziedziny, lata, okresy } = p;
  const osoby = useMemo(() => zOkresu({ osoby: wszyscy, kategorie, dziedziny, lata, okresy }, stan.okres), [wszyscy, kategorie, dziedziny, lata, okresy, stan.okres]);
  const okres = [...lata, ...okresy].find(o => o.key === stan.okres);
  const { lista, zaMalo } = uloz(osoby, stan);
  const kategoria = kategorie.find(k => k.key === stan.kategoria);
  const osoba = new Map(osoby.map(o => [o.id, o]));
  const nizszyProg = PROGI.filter(p => p < stan.min && zaMalo.some(x => x.m.n >= p)).at(-1);
  return (
    <section aria-label="Ranking" id="ranking" className="pk-kotwica">
      <Kategorie kategorie={kategorie} stan={stan} zmien={zmien} ilu={s => uloz(osoby, s).lista.length} />
      {/* Po lewej, kogo widać, po prawej kolejność. Centyl dotyczy tylko przewagi, więc przy innym sortowaniu znika. */}
      <div className="pk-rank-pasek">
        <div className="pk-rank-kto">
          <span aria-live="polite"><b>{lista.length}</b> z {osoby.length} analityków</span>
          <label>Okres <select value={stan.okres} onChange={e => zmien(zOkresem(stan, e.target.value))}>
            <option value="">cały czas</option>
            <optgroup label="Okresy">{okresy.map(o => <option key={o.key} value={o.key}>{o.label}</option>)}</optgroup>
            <optgroup label="Lata">{lata.map(o => <option key={o.key} value={o.key}>{o.label}</option>)}</optgroup>
          </select></label>
          <label>min. <select value={stan.min} onChange={e => zmien({ min: Number(e.target.value) })}>
            {PROGI.map(p => <option key={p} value={p}>{p}</option>)}
          </select> ocenionych tez</label>
        </div>
        <div className="pk-rank-sort">
          <label>Sortuj <select value={stan.sort} onChange={e => zmien({ sort: e.target.value as Sortowanie })}>
            {Object.entries(sortowania).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
          </select></label>
          {stan.sort === "przewaga" && (
            <div className="pk-rank-centyl" role="group" aria-label="Centyl przewagi, według którego sortujemy">
              <span>centyl</span>
              <div className="pk-segment">
                {CENTYLE.map(c => <button key={c} type="button" aria-pressed={stan.centyl === c} className={stan.centyl === c ? "on" : ""} title={nazwyCentyli[c]} onClick={() => zmien({ centyl: c })}>{c}</button>)}
              </div>
            </div>
          )}
        </div>
      </div>
      {stan.centyl !== CENTYL && <p className="pk-rank-opis">{stan.centyl === 10
        ? "Ocena ostrożna: przewaga jest najpewniej co najmniej taka jak podana (z około 90-procentową pewnością). Zyskują osoby z dużą liczbą tez."
        : "Ocena optymistyczna: przewaga najpewniej nie jest większa niż podana (z około 90-procentową pewnością). Zyskują osoby z małą liczbą tez."}</p>}
      {okres && <p className="pk-rank-opis">Oceny z okresu: <b>{okres.label}</b>. Prognoza należy do roku, w którym padła po raz pierwszy. Tez jest tu mniej, więc wyniki są mniej pewne, a z ostatnich lat widać tylko te, które już dało się rozliczyć.</p>}
      <CentylKontekst value={stan.centyl}>
      <div className="pk-ranking">
        {lista.map(({ w, m }, i) => (
          <Fragment key={w.id}>
            {m.n < PROG && (i === 0 || lista[i - 1].m.n >= PROG) && (
              <div className="pk-malo">
                <h2 className="pk-h2">Mniej niż {PROG} ocenionych tez</h2>
                <p>Przy tak małej liczbie o wyniku decyduje kilka trafień, dlatego te osoby są poza główną kolejnością.</p>
              </div>
            )}
            {kategoria || okres ? <KartaWycinka o={osoba.get(w.id)!} m={m} kategoria={kategoria} okres={okres} /> : <div>{osoba.get(w.id)!.karta}</div>}
          </Fragment>
        ))}
      </div>
      </CentylKontekst>
      {!lista.length && <p className="pk-empty">Nikt nie spełnia tych warunków.</p>}
      {zaMalo.length > 0 && (
        <p className="pk-fine">
          Za mało ocenionych tez{kategoria && " w tej kategorii"}{okres && " w tym okresie"}: {zaMalo.map(x => `${x.w.name} (${x.m.n})`).join(", ")}.
          {nizszyProg && <> <button className="pk-czysc" onClick={() => zmien({ min: nizszyProg })}>Pokaż od {nizszyProg} tez</button></>}
        </p>
      )}
    </section>
  );
}

/** Krótkie nazwy na zakładkach, żeby wszystkie zmieściły się w jednym rzędzie; pełna jest w podpowiedzi. */
const krotkie: Record<string, string> = {
  "rosja-ukraina": "Rosja i Ukraina", "chiny-azja": "Chiny i Azja", gospodarka: "Gospodarka", europa: "Europa i NATO", "polska-bezpieczenstwo": "Bezpieczeństwo Polski",
  usa: "USA", "bliski-wschod": "Bliski Wschód", inne: "Technologia", "polska-polityka": "Polityka krajowa",
};

/** Jeden rząd zakładek; gdy się nie mieści, przewija się w bok, a wybrana zakładka zawsze jest widoczna. */
function Kategorie({ kategorie, stan, zmien, ilu }: { kategorie: Props["kategorie"]; stan: Stan; zmien: (z: Partial<Stan>) => void; ilu: (s: Stan) => number }) {
  const rzad = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const r = rzad.current;
    if (!r) return;
    // Przy wczytywaniu rząd bywa jeszcze ukryty (szerokość 0), więc czekamy, aż dostanie rozmiar.
    const o = new ResizeObserver(() => {
      const on = r.querySelector<HTMLElement>("[aria-pressed=true]");
      if (on) r.scrollLeft = on.offsetLeft - (r.clientWidth - on.offsetWidth) / 2;
    });
    o.observe(r);
    return () => o.disconnect();
  }, [stan.kategoria]);
  return (
    <div className="pk-rank-kategorie" role="group" aria-label="Kategoria" ref={rzad}>
      {[{ key: "", label: "Wszystkie" }, ...kategorie].map(k => {
        const s = zKategoria(stan, k.key), n = ilu(s), on = stan.kategoria === k.key;
        return (
          <button key={k.key} type="button" aria-pressed={on} className={n ? "" : "pusta"} onClick={() => zmien(s)}
            title={`${k.label}: ${n} ${odmiana(n, "analityk", "analityków", "analityków")}`}>{krotkie[k.key] ?? k.label}</button>
        );
      })}
    </div>
  );
}

/** Karta analityka z miarami z jednej kategorii, z wybranych lat albo z obu naraz. */
function KartaWycinka({ o, m, kategoria, okres }: { o: Osoba; m: Miary; kategoria?: { key: string; label: string }; okres?: Okres }) {
  const wycinek = [kategoria, okres].filter(x => x != null), adres = new URLSearchParams();
  if (kategoria) adres.set("dziedzina", kategoria.key);
  if (okres) adres.set("okres", okres.key);
  const cel = { label: `${o.name} – ${wycinek.map(x => x.label).join(", ")}`, entity: { type: "profile", key: `${o.id}/${wycinek.map(x => x.key).join("/")}`, parentKey: o.id }, path: "scripts/zbuduj.py", kind: "dispute" as const };
  return (
    <section className="pk-card" {...dk(cel)}>
      <Link href={`/analitycy/${o.id}?${adres}#predykcje`} className="pk-card-head">
        {o.avatar}
        <span>
          <strong>{o.name}</strong>
          <small className="mono">{m.n} {odmiana(m.n, "oceniona prognoza", "ocenione prognozy", "ocenionych prognoz")}{kategoria && " w tej kategorii"}{okres && ` · ${okres.label}`}{!kategoria && !okres && o.otwarte > 0 && ` · ${o.otwarte} czeka na wynik`}</small>
        </span>
        <span className="pk-card-go">Zobacz predykcje <ChevronRight size={14} /></span>
      </Link>
      <div className="pk-tiles pk-tiles-4">
        <Kafelek label="Trafność ponad oczekiwania" liczba={m.score == null ? null : <Przewaga score={m.score} ci={m.ci} band={m.band} color={o.color} />} cel={cel}
          opis={[`trafność ${m.hitRate}% przy oczekiwanej ${m.expectedRate}% · ${tez(m.n)}`, ciTekst(m.ci), m.unverifiable == null ? "" : `niesprawdzalnych tez: ${m.unverifiable}%`]} />
        <Kafelek label="Trafione tezy" liczba={m.score == null || m.hitRate == null ? null : <Liczba value={m.hitRate} unit="%" color={o.color} />}
          opis={[`${tez(m.n)} · oczekiwano ${m.expectedRate}%`]} />
        <Kafelek label="Jakość wyjaśnień" subiektywna liczba={m.explain.score == null ? null : <Liczba value={m.explain.score} unit=" / 100" color={o.color} />}
          opis={[`z ${m.explain.n} ${odmiana(m.explain.n, "materiału", "materiałów", "materiałów")}${kategoria ? ", w których ta kategoria przeważa" : ""}`]} />
        <Kafelek label="Śmiałe tezy" liczba={m.bold == null ? null : <Liczba value={m.bold} unit="%" color={o.color} />}
          opis={m.boldCount ? [`${m.boldCount.n} z ${m.boldCount.of} sprawdzalnych tez miało w dniu wypowiedzi najwyżej 35% szans`] : []} />
      </div>
    </section>
  );
}

const Liczba = ({ value, unit, color }: { value: number; unit: string; color: string }) => (
  <>
    <strong className="pk-tile-value"><span className="mono">{value}</span><em>{unit}</em></strong>
    <Meter value={value} color={color} />
  </>
);

function Kafelek({ label, liczba, opis, cel, subiektywna }: { label: string; subiektywna?: boolean; liczba: ReactNode; opis: string[]; cel?: Parameters<typeof Komentuj>[0]["cel"] }) {
  return (
    <div className="pk-tile-wrap">
      <div className="pk-tile pk-tile-stat">
        <span className="pk-tile-label">{label}</span>
        {subiektywna && <span className="pk-chip pk-subiektywna">ocena subiektywna</span>}
        {liczba == null ? <strong className="pk-tile-null">za mało danych</strong> : (
          <>
            {liczba}
            {opis.filter(Boolean).map(t => <small key={t} className="pk-tile-note mono">{t}</small>)}
          </>
        )}
      </div>
      {cel && <Komentuj cel={cel} ikona />}
    </div>
  );
}
