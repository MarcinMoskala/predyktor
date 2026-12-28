// Filtrowanie i sortowanie rankingu. Bez zależności od danych, bo działa w przeglądarce, a pełny zbiór danych jest na to za duży.

export interface Miary {
  score: number | null; ci: [number | null, number | null]; /** 10. i 90. centyl przewagi */ band: [number | null, number | null]; exact: [number, number] | null;
  hitRate: number | null; expectedRate: number | null;
  /** ocenione tezy */ n: number; predictions: number; /** % tez niesprawdzalnych */ unverifiable: number | null;
  /** jakość wyjaśnień: średnia ważona i liczba materiałów */ explain: { score: number | null; n: number };
  /** Śmiałość: odsetek tez śmiałych (szansa najwyżej 35%) wśród sprawdzalnych. */ bold: number | null;
  boldCount?: { n: number; of: number };
}
export interface Wiersz { id: string; name: string; total: Miary; domains: Record<string, Miary> }

export const sortowania = {
  przewaga: "Przewaga (pp)",
  trafnosc: "Odsetek trafionych tez",
  wyjasnienia: "Jakość wyjaśnień (subiektywna)",
  smialosc: "Odsetek śmiałych tez",
  liczba: "Liczba ocenionych tez",
  sprawdzalnosc: "Najmniej tez niesprawdzalnych",
  nazwisko: "Nazwisko (A–Z)",
} as const;
export type Sortowanie = keyof typeof sortowania;

/** Najniższy próg to MIN_N ze scripts/zbuduj.py: poniżej niego nie podajemy wyniku. */
export const PROGI = [8, 20, 50, 100] as const;
/** Tyle ocenionych tez musi mieć źródło, żeby dostać kartę (PROG_ZRODLA). Wynik z mniejszej liczby oznaczamy jako niepewny. */
export const PROG = 20;
/** W kategorii i w wybranym okresie tez jest mniej, więc domyślnie pokazujemy każdego, komu podajemy wynik. */
export const progDla = (kategoria: string, okres = ""): number => (kategoria || okres ? PROGI[0] : PROG);

export const CENTYLE = [10, 50, 90] as const;
export type Centyl = (typeof CENTYLE)[number];
export const CENTYL: Centyl = 50;

/** `centyl` to ustawienie sortowania według przewagi; przy innym sortowaniu zawsze CENTYL. */
export interface Stan { kategoria: string; /** klucz z lib/okresy, puste = cały czas */ okres: string; min: number; sort: Sortowanie; centyl: Centyl }
export const domyslny: Stan = { kategoria: "", okres: "", min: PROG, sort: "przewaga", centyl: CENTYL };

/** Zmiana kategorii albo okresu zmienia też próg, chyba że czytelnik ustawił własny. */
const zProgiem = (s: Stan, z: Partial<Stan>): Stan => {
  const n = { ...s, ...z };
  return { ...n, min: s.min === progDla(s.kategoria, s.okres) ? progDla(n.kategoria, n.okres) : s.min };
};
export const zKategoria = (s: Stan, kategoria: string) => zProgiem(s, { kategoria });
export const zOkresem = (s: Stan, okres: string) => zProgiem(s, { okres });

/** Stan z adresu strony; nieznane wartości zastępuje domyślnymi. */
export function czytaj(p: { get(k: string): string | null }, kategorie: string[], okresy: string[] = []): Stan {
  const z = p.get("kategoria") ?? "", kategoria = kategorie.includes(z) ? z : "", o = p.get("okres") ?? "", okres = okresy.includes(o) ? o : "", min = Number(p.get("min")), sort = p.get("sort") ?? "";
  const s: Stan = {
    kategoria, okres,
    min: (PROGI as readonly number[]).includes(min) ? min : progDla(kategoria, okres),
    sort: Object.hasOwn(sortowania, sort) ? (sort as Sortowanie) : "przewaga",
    centyl: CENTYLE.find(c => String(c) === p.get("centyl")) ?? CENTYL,
  };
  return s.sort === "przewaga" ? s : { ...s, centyl: CENTYL };
}
export function zapisz(s: Stan): string {
  const p = new URLSearchParams();
  if (s.kategoria) p.set("kategoria", s.kategoria);
  if (s.okres) p.set("okres", s.okres);
  if (s.min !== progDla(s.kategoria, s.okres)) p.set("min", String(s.min));
  if (s.sort !== "przewaga") p.set("sort", s.sort);
  if (s.sort === "przewaga" && s.centyl !== CENTYL) p.set("centyl", String(s.centyl));
  return p.toString();
}

/** Przewaga na wybranym centylu; 50 to zwykły wynik. Różnica przed zaokrągleniem, żeby remis na stronie nie dawał przypadkowej kolejności. */
export function naCentylu(m: Pick<Miary, "score" | "band"> & { exact?: Miary["exact"] }, c: Centyl): number | null {
  if (m.score == null) return null;
  return c === 10 ? m.band[0] : c === 90 ? m.band[1] : m.exact ? m.exact[0] - m.exact[1] : m.score;
}
const klucze: Record<Exclude<Sortowanie, "nazwisko" | "przewaga">, (m: Miary) => number | null> = {
  trafnosc: m => (m.score == null ? null : m.exact?.[0] ?? null),
  wyjasnienia: m => m.explain.score,
  smialosc: m => m.bold,
  liczba: m => m.n,
  sprawdzalnosc: m => (m.unverifiable == null ? null : -m.unverifiable),
};
const nazwisko = (w: { name: string }) => w.name.split(" ").at(-1)!;

export interface Pozycja { w: Wiersz; m: Miary }
/** `lista`: kto spełnia warunki, w wybranej kolejności (bez danych na końcu); osoby z mniej niż PROG tezami zawsze po pozostałych, bo kilka trafień dawałoby pierwsze miejsce. `zaMalo`: kto ma w kategorii tezy, ale mniej niż próg. */
export function uloz(wiersze: Wiersz[], s: Stan): { lista: Pozycja[]; zaMalo: Pozycja[] } {
  const zMiara = wiersze.flatMap(w => { const m = s.kategoria ? w.domains[s.kategoria] : w.total; return m ? [{ w, m }] : []; });
  const lista = zMiara.filter(x => x.m.n >= s.min), przewaga = (m: Miary) => naCentylu(m, s.centyl);
  const poNazwisku = (a: Pozycja, b: Pozycja) => nazwisko(a.w).localeCompare(nazwisko(b.w), "pl");
  const malejaco = (f: (m: Miary) => number | null) => (a: Pozycja, b: Pozycja) => {
    const x = f(a.m) ?? -Infinity, y = f(b.m) ?? -Infinity;
    return x === y ? 0 : y - x;
  };
  const glowne = s.sort === "nazwisko" ? poNazwisku : malejaco(s.sort === "przewaga" ? przewaga : klucze[s.sort]);
  return {
    lista: [...lista].sort((a, b) => Number(a.m.n < PROG) - Number(b.m.n < PROG) || glowne(a, b) || malejaco(przewaga)(a, b) || poNazwisku(a, b)),
    zaMalo: zMiara.filter(x => x.m.n < s.min).sort((a, b) => b.m.n - a.m.n || poNazwisku(a, b)),
  };
}
